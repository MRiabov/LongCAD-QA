package validate_and_export_release

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"io"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/google/uuid"
	"github.com/parquet-go/parquet-go"

	"github.com/MRiabov/LongCAD-QA/generator/internal/iocontracts"
	"github.com/MRiabov/LongCAD-QA/generator/internal/shared"
)

// writePublicationTable writes one typed table into a synthetic release.
func writePublicationTable[T any](t *testing.T, path string, rows []T, schemaVersion string) {
	t.Helper()
	if err := shared.WriteParquetPart(path, rows, shared.PartMetadata{
		PipelineStage:    iocontracts.Stem05ValidateAndExportRelease,
		SchemaVersion:    schemaVersion,
		GeneratorVersion: "test",
		Complete:         true,
	}); err != nil {
		t.Fatalf("write %s: %v", path, err)
	}
}

// writePublicationFixture builds a release with a UUID at a struct field, a
// UUID inside a list-of-struct, and a top-level UUID column.
func writePublicationFixture(t *testing.T) (string, uuid.UUID, uuid.UUID, uuid.UUID) {
	t.Helper()
	releaseDir := t.TempDir()
	entity := uuid.MustParse("11111111-1111-5111-8111-111111111111")
	measurement := uuid.MustParse("22222222-2222-5222-8222-222222222222")
	failureID := uuid.MustParse("33333333-3333-5333-8333-333333333333")

	row := fullExportRow()
	row.GoldAnswer = iocontracts.AnswerValue{
		ValueKind: "entity",
		Entity: &iocontracts.EntityAnswer{
			EntityKey:  entity,
			EntityType: iocontracts.CADGraphEntityFace,
		},
	}
	row.AnswerEvidence.EvidenceRefs = []iocontracts.EvidenceRef{
		{
			ValueKind:   iocontracts.EvidenceRefGraphEntity,
			GraphEntity: &iocontracts.EntityEvidenceRef{EntityKey: entity},
		},
		{
			ValueKind:   iocontracts.EvidenceRefMeasurement,
			Measurement: &iocontracts.MeasurementEvidenceRef{MeasurementID: measurement},
		},
	}
	writePublicationTable(t, filepath.Join(releaseDir, "release.parquet"), iocontracts.ReleaseTable{row}, "cadqa-release-v2")
	writePublicationTable(t, filepath.Join(releaseDir, "failures.parquet"), []shared.FailureRecord{{
		FailureID:   failureID,
		ReasonCode:  "unknown_method",
		Disposition: iocontracts.FailureDispositionCorpusDefect,
		Detail:      "a synthetic failure",
	}}, "cadqa-failure-record-v1")
	if err := os.WriteFile(filepath.Join(releaseDir, "manifest.json"), []byte("{\"task_count\": 1}\n"), 0o644); err != nil {
		t.Fatalf("write manifest: %v", err)
	}
	if err := os.WriteFile(filepath.Join(releaseDir, "dataset-card.md"), []byte(
		"---\nlicense: mit\n---\n# Synthetic release\n\nThe card body.\n",
	), 0o644); err != nil {
		t.Fatalf("write dataset card: %v", err)
	}
	return releaseDir, entity, measurement, failureID
}

// readPublicationRows reads every row of a Parquet file and its schema.
func readPublicationRows(t *testing.T, path string) (*parquet.Schema, []parquet.Row) {
	t.Helper()
	file, err := os.Open(path)
	if err != nil {
		t.Fatalf("open %s: %v", path, err)
	}
	defer file.Close()
	info, err := file.Stat()
	if err != nil {
		t.Fatalf("stat %s: %v", path, err)
	}
	table, err := parquet.OpenFile(file, info.Size())
	if err != nil {
		t.Fatalf("open Parquet %s: %v", path, err)
	}
	reader := parquet.NewReader(table)
	defer reader.Close()
	var rows []parquet.Row
	batch := make([]parquet.Row, 16)
	for {
		count, readErr := reader.ReadRows(batch)
		for index := 0; index < count; index++ {
			rows = append(rows, batch[index].Clone())
		}
		if errors.Is(readErr, io.EOF) {
			break
		}
		if readErr != nil {
			t.Fatalf("read %s: %v", path, readErr)
		}
		if count == 0 {
			break
		}
	}
	return table.Schema(), rows
}

// rowByColumn groups one row's values by column index, keeping value order.
func rowByColumn(row parquet.Row) map[int][]parquet.Value {
	grouped := make(map[int][]parquet.Value)
	for _, value := range row {
		grouped[value.Column()] = append(grouped[value.Column()], value)
	}
	return grouped
}

func topLevelColumns(schema *parquet.Schema) []string {
	fields := schema.Fields()
	names := make([]string, len(fields))
	for index, field := range fields {
		names[index] = field.Name()
	}
	return names
}

func sameLeafValue(left, right parquet.Value) bool {
	if left.IsNull() || right.IsNull() {
		return left.IsNull() && right.IsNull()
	}
	return left.Kind() == right.Kind() && bytes.Equal(left.Bytes(), right.Bytes())
}

// assertPublicationTable checks the bundle table against its release table: the
// declared top-level order, no UUID column left, the same rows, and the same
// values with UUID values rendered as text.
func assertPublicationTable(t *testing.T, releasePath, bundlePath string, declared []string) {
	t.Helper()
	releaseSchema, releaseRows := readPublicationRows(t, releasePath)
	bundleSchema, bundleRows := readPublicationRows(t, bundlePath)
	if got := topLevelColumns(bundleSchema); strings.Join(got, ",") != strings.Join(declared, ",") {
		t.Fatalf("%s columns = %v, want %v", bundlePath, got, declared)
	}
	releasePaths := releaseSchema.Columns()
	bundleIndex := make(map[string]int, len(bundleSchema.Columns()))
	for index, path := range bundleSchema.Columns() {
		bundleIndex[columnPathKey(path)] = index
	}
	for _, path := range bundleSchema.Columns() {
		leaf, ok := bundleSchema.Lookup(path...)
		if !ok {
			t.Fatalf("%s: cannot find column %v", bundlePath, path)
		}
		if isUUIDShape(leaf.Node) {
			t.Fatalf("%s still carries a UUID column %v", bundlePath, path)
		}
	}
	if len(releaseRows) != len(bundleRows) {
		t.Fatalf("%s has %d rows, the release has %d", bundlePath, len(bundleRows), len(releaseRows))
	}
	for rowIndex := range releaseRows {
		releaseByColumn := rowByColumn(releaseRows[rowIndex])
		bundleByColumn := rowByColumn(bundleRows[rowIndex])
		for releaseColumn, path := range releasePaths {
			leaf, ok := releaseSchema.Lookup(path...)
			if !ok {
				t.Fatalf("%s: cannot find column %v", releasePath, path)
			}
			mapped, ok := bundleIndex[columnPathKey(path)]
			if !ok {
				t.Fatalf("%s dropped column %v", bundlePath, path)
			}
			releaseValues := releaseByColumn[releaseColumn]
			bundleValues := bundleByColumn[mapped]
			if len(releaseValues) != len(bundleValues) {
				t.Fatalf("row %d column %v has %d values, the bundle has %d", rowIndex, path, len(releaseValues), len(bundleValues))
			}
			for valueIndex := range releaseValues {
				if isUUIDShape(leaf.Node) {
					if releaseValues[valueIndex].IsNull() {
						if !bundleValues[valueIndex].IsNull() {
							t.Fatalf("row %d column %v: a null UUID became %q", rowIndex, path, bundleValues[valueIndex].ByteArray())
						}
						continue
					}
					identifier, err := uuid.FromBytes(releaseValues[valueIndex].ByteArray())
					if err != nil {
						t.Fatalf("row %d column %v: %v", rowIndex, path, err)
					}
					if got := string(bundleValues[valueIndex].ByteArray()); got != identifier.String() {
						t.Fatalf("row %d column %v = %q, want %q", rowIndex, path, got, identifier.String())
					}
					continue
				}
				if !sameLeafValue(releaseValues[valueIndex], bundleValues[valueIndex]) {
					t.Fatalf("row %d column %v changed: %q -> %q",
						rowIndex, path, releaseValues[valueIndex].ByteArray(), bundleValues[valueIndex].ByteArray())
				}
			}
		}
	}
}

func TestPublicationExportOrdersColumnsAndConvertsUUIDs(t *testing.T) {
	releaseDir, _, _, _ := writePublicationFixture(t)
	bundleDir := filepath.Join(releaseDir, publicationDirName)
	summary, err := writePublicationExport(releaseDir, bundleDir)
	if err != nil {
		t.Fatalf("write publication export: %v", err)
	}
	if summary.taskCount != 1 {
		t.Fatalf("publication task count = %d, want 1", summary.taskCount)
	}
	assertPublicationTable(t,
		filepath.Join(releaseDir, "release.parquet"),
		filepath.Join(bundleDir, "release.parquet"),
		publicationTables[0].columns,
	)
	assertPublicationTable(t,
		filepath.Join(releaseDir, "failures.parquet"),
		filepath.Join(bundleDir, "failures.parquet"),
		publicationTables[1].columns,
	)
}

func TestPublicationExportRefusesUndeclaredOrAbsentColumns(t *testing.T) {
	t.Run("undeclared", func(t *testing.T) {
		type failuresWithExtra struct {
			FailureID       uuid.UUID                 `parquet:"failure_id"`
			PipelineStage   shared.PipelineStage      `parquet:"pipeline_stage"`
			ProgramID       string                    `parquet:"program_id"`
			TaskID          *string                   `parquet:"task_id,optional"`
			InputSHA256     *string                   `parquet:"input_sha256,optional"`
			ReasonCode      string                    `parquet:"reason_code"`
			Disposition     shared.FailureDisposition `parquet:"disposition"`
			Detail          string                    `parquet:"detail"`
			ProgramLine     *int64                    `parquet:"program_line,optional"`
			ProgramSpan     *shared.ProgramSpan       `parquet:"program_span,optional"`
			OccurrenceCount int64                     `parquet:"occurrence_count"`
			Extra           string                    `parquet:"extra"`
		}
		releaseDir, _, _, _ := writePublicationFixture(t)
		writePublicationTable(t, filepath.Join(releaseDir, "failures.parquet"),
			[]failuresWithExtra{{
				FailureID:   uuid.New(),
				ReasonCode:  "unknown_method",
				Disposition: iocontracts.FailureDispositionCorpusDefect,
				Detail:      "a synthetic failure",
				Extra:       "carried by mistake",
			}}, "cadqa-failure-record-v1")
		_, err := writePublicationExport(releaseDir, filepath.Join(releaseDir, publicationDirName))
		if err == nil || !strings.Contains(err.Error(), "extra") {
			t.Fatalf("publication export error = %v, want the undeclared column", err)
		}
	})
	t.Run("absent", func(t *testing.T) {
		type failuresWithoutDetail struct {
			ReasonCode string `parquet:"reason_code"`
		}
		releaseDir, _, _, _ := writePublicationFixture(t)
		writePublicationTable(t, filepath.Join(releaseDir, "failures.parquet"),
			[]failuresWithoutDetail{{ReasonCode: "unknown_method"}}, "cadqa-failure-record-v1")
		_, err := writePublicationExport(releaseDir, filepath.Join(releaseDir, publicationDirName))
		if err == nil || !strings.Contains(err.Error(), "detail") {
			t.Fatalf("publication export error = %v, want the absent declared column", err)
		}
	})
}

func TestPublicationExportRequiresTheReleaseTable(t *testing.T) {
	releaseDir := t.TempDir()
	writePublicationTable(t, filepath.Join(releaseDir, "failures.parquet"), []shared.FailureRecord{{
		FailureID:   uuid.New(),
		ReasonCode:  "unknown_method",
		Disposition: iocontracts.FailureDispositionCorpusDefect,
		Detail:      "a synthetic failure",
	}}, "cadqa-failure-record-v1")
	if _, err := writePublicationExport(releaseDir, filepath.Join(releaseDir, publicationDirName)); err == nil ||
		!strings.Contains(err.Error(), "release.parquet") {
		t.Fatalf("publication export error = %v, want the missing release table", err)
	}
}

func TestPublicationReadmeDeclaresOneConfigPerTable(t *testing.T) {
	releaseDir, _, _, _ := writePublicationFixture(t)
	bundleDir := filepath.Join(releaseDir, publicationDirName)
	if _, err := writePublicationExport(releaseDir, bundleDir); err != nil {
		t.Fatalf("write publication export: %v", err)
	}
	data, err := os.ReadFile(filepath.Join(bundleDir, "README.md"))
	if err != nil {
		t.Fatalf("read README: %v", err)
	}
	readme := string(data)
	for _, expected := range []string{
		"---\npretty_name: LongCAD-QA\n",
		"size_categories:\n- n<1K\n",
		"- config_name: tasks\n  default: true\n  data_files:\n  - split: rows\n    path: release.parquet\n",
		"- config_name: failures\n  data_files:\n  - split: rows\n    path: failures.parquet\n",
		"# Synthetic release\n\nThe card body.",
		"## Publication export",
	} {
		if !strings.Contains(readme, expected) {
			t.Errorf("README is missing %q", expected)
		}
	}
	if strings.Contains(readme, "license: mit") {
		t.Error("README kept the release card's own frontmatter")
	}
}

// TestPublicationExportIsDeterministic pins the contract's re-run promise: the
// same release produces the same bundle bytes.
func TestPublicationExportIsDeterministic(t *testing.T) {
	releaseDir, _, _, _ := writePublicationFixture(t)
	first := filepath.Join(t.TempDir(), "first")
	second := filepath.Join(t.TempDir(), "second")
	if _, err := writePublicationExport(releaseDir, first); err != nil {
		t.Fatalf("first publication export: %v", err)
	}
	if _, err := writePublicationExport(releaseDir, second); err != nil {
		t.Fatalf("second publication export: %v", err)
	}
	firstDigest, _, err := publicationTreeDigest(first)
	if err != nil {
		t.Fatalf("hash the first bundle: %v", err)
	}
	secondDigest, _, err := publicationTreeDigest(second)
	if err != nil {
		t.Fatalf("hash the second bundle: %v", err)
	}
	if firstDigest != secondDigest {
		t.Fatalf("the same release produced two bundles: %s != %s", firstDigest, secondDigest)
	}
}

func TestPublicationSizeBucketBoundaries(t *testing.T) {
	cases := []struct {
		count int
		want  publicationBucket
	}{
		{0, publicationLT1K},
		{999, publicationLT1K},
		{1_000, publicationLT10K},
		{9_999, publicationLT10K},
		{10_000, publicationLT100K},
		{99_999, publicationLT100K},
		{100_000, publicationLT1M},
		{999_999, publicationLT1M},
		{1_000_000, publicationGT1M},
	}
	for _, item := range cases {
		if got := publicationSizeBucket(item.count); got != item.want {
			t.Errorf("publicationSizeBucket(%d) = %q, want %q", item.count, got, item.want)
		}
	}
}

func TestRunWritesThePublicationExport(t *testing.T) {
	runDir := t.TempDir()
	input := fullExportInput(t, runDir)
	output, err := Run(context.Background(), input)
	if err != nil {
		t.Fatalf("full export: %v", err)
	}
	bundleDir := filepath.Join(output.ReleasePath, publicationDirName)
	for _, name := range []string{"release.parquet", "failures.parquet", "absence-ledger.parquet", "family-split-registry.parquet", "manifest.json", "README.md"} {
		if _, err := os.Stat(filepath.Join(bundleDir, name)); err != nil {
			t.Fatalf("publication artifact %s: %v", name, err)
		}
	}
	for _, excluded := range []string{"review-ledger.parquet", "residual-ledger.parquet"} {
		if _, err := os.Stat(filepath.Join(bundleDir, excluded)); err == nil {
			t.Fatalf("publication carries the internal %s", excluded)
		}
	}
	assertPublicationTable(t,
		filepath.Join(output.ReleasePath, "release.parquet"),
		filepath.Join(bundleDir, "release.parquet"),
		publicationTables[0].columns,
	)
	manifest, err := os.ReadFile(filepath.Join(bundleDir, "manifest.json"))
	if err != nil {
		t.Fatalf("read publication manifest: %v", err)
	}
	releaseManifest, err := os.ReadFile(filepath.Join(output.ReleasePath, "manifest.json"))
	if err != nil {
		t.Fatalf("read release manifest: %v", err)
	}
	var published, typed map[string]json.RawMessage
	if err := json.Unmarshal(manifest, &published); err != nil {
		t.Fatalf("parse publication manifest: %v", err)
	}
	if err := json.Unmarshal(releaseManifest, &typed); err != nil {
		t.Fatalf("parse release manifest: %v", err)
	}
	digest, err := fileDigest(filepath.Join(bundleDir, "release.parquet"))
	if err != nil {
		t.Fatalf("hash publication release: %v", err)
	}
	var publishedHash string
	if err := json.Unmarshal(published["release_table_file_sha256"], &publishedHash); err != nil {
		t.Fatalf("read publication release hash: %v", err)
	}
	if publishedHash != digest {
		t.Errorf("publication manifest hash = %q, want %q", publishedHash, digest)
	}
	if _, ok := published["release_table_sha256"]; ok {
		t.Error("publication manifest still carries release_table_sha256")
	}
	var typedHash, copiedTypedHash string
	if err := json.Unmarshal(typed["release_table_sha256"], &typedHash); err != nil {
		t.Fatalf("read release hash: %v", err)
	}
	if err := json.Unmarshal(published["typed_release_table_sha256"], &copiedTypedHash); err != nil {
		t.Fatalf("read publication typed hash: %v", err)
	}
	if typedHash != copiedTypedHash {
		t.Errorf("publication typed hash = %q, want %q", copiedTypedHash, typedHash)
	}
}

// TestRunRefreshesThePublicationBundleOfAnExistingRelease covers the fixed
// release identity: a second pass over the same release inputs finds the same
// release table, and the bundle is brought back even when it was removed.
func TestRunRefreshesThePublicationBundleOfAnExistingRelease(t *testing.T) {
	runDir := t.TempDir()
	input := fullExportInput(t, runDir)
	first, err := Run(context.Background(), input)
	if err != nil {
		t.Fatalf("first full export: %v", err)
	}
	readme := filepath.Join(first.ReleasePath, publicationDirName, "README.md")
	if err := os.Remove(readme); err != nil {
		t.Fatalf("remove the publication README: %v", err)
	}
	second, err := Run(context.Background(), input)
	if err != nil {
		t.Fatalf("second full export: %v", err)
	}
	if second.ReleasePath != first.ReleasePath {
		t.Fatalf("release path changed: %q -> %q", first.ReleasePath, second.ReleasePath)
	}
	if _, err := os.Stat(readme); err != nil {
		t.Fatalf("the second pass did not restore the publication README: %v", err)
	}
}
