package validate_and_export_release

// The publication export is the bundle uploaded to the Hugging Face Hub. It is
// a derived copy of the release tables: the same rows and values, with every
// Parquet UUID logical column rendered as canonical text and the columns in the
// declared reader-first order. The contract is
// `05-validate-and-export-release/publication-export.md`.

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"reflect"
	"sort"
	"strings"

	"github.com/google/uuid"
	"github.com/parquet-go/parquet-go"
	"github.com/parquet-go/parquet-go/format"
)

const (
	publicationDirName     = "publication"
	publicationSplit       = "rows"
	publicationDefaultName = "tasks"
	releaseTableName       = "release"
)

// publicationTable is one table in the bundle and its declared column order.
type publicationTable struct {
	name       string
	configName string
	columns    []string
}

// publicationTables is the contract's table list: the config names the Hub
// shows, and the reader-first order of every column. A column added to a release
// table is added here in the same change; the export refuses a table that
// disagrees with its list.
var publicationTables = []publicationTable{
	{
		name:       "release",
		configName: "tasks",
		columns: []string{
			"prompt",
			"gold_answer",
			"answer_format",
			"answer_meaning",
			"choices",
			"target_category",
			"task_reasoning_step_count",
			"clue_types",
			"clue_operations",
			"clue_reduction_form_profile",
			"geometry_required",
			"split",
			"scoring_rule",
			"answer_schema_version",
			"task_id",
			"program_id",
			"cadevolve_program_family_id",
			"definition_sha256",
			"prompt_sha256",
			"program_sha256",
			"answer_sha256",
			"answer_evidence",
		},
	},
	{
		name:       "failures",
		configName: "failures",
		columns: []string{
			"reason_code",
			"detail",
			"pipeline_stage",
			"disposition",
			"program_line",
			"program_span",
			"occurrence_count",
			"task_id",
			"program_id",
			"failure_id",
			"input_sha256",
		},
	},
	{
		name:       "absence-ledger",
		configName: "absence",
		columns: []string{
			"subject_kind",
			"subject_identity",
			"deficit_class",
			"reason_code",
			"disposition",
			"evidence",
			"pipeline_stage",
			"run_id",
			"release_id",
			"ledger_id",
			"evidence_sha256",
		},
	},
	{
		name:       "task-provenance",
		configName: "provenance",
		columns: []string{
			"task_id",
			"source_label",
			"split",
			"run_id",
			"release_id",
		},
	},
	{
		name:       "family-split-registry",
		configName: "families",
		columns: []string{
			"cadevolve_program_family_id",
			"split",
		},
	},
}

// publicationSummary reports what the export wrote.
type publicationSummary struct {
	tables    []publicationTable
	taskCount int
	bucket    publicationBucket
}

// publicationBucket is the Hub's row-count bucket, spelled as the Hub spells it.
type publicationBucket string

const (
	publicationLT1K   publicationBucket = "n<1K"
	publicationLT10K  publicationBucket = "1K<n<10K"
	publicationLT100K publicationBucket = "10K<n<100K"
	publicationLT1M   publicationBucket = "100K<n<1M"
	publicationGT1M   publicationBucket = "n>1M"
)

// publicationSizeBucket returns the Hub bucket for a task count.
func publicationSizeBucket(taskCount int) publicationBucket {
	switch {
	case taskCount < 1_000:
		return publicationLT1K
	case taskCount < 10_000:
		return publicationLT10K
	case taskCount < 100_000:
		return publicationLT100K
	case taskCount < 1_000_000:
		return publicationLT1M
	default:
		return publicationGT1M
	}
}

// writePublicationExport writes the bundle for one release directory.
func writePublicationExport(releaseDir, publicationDir string) (publicationSummary, error) {
	if _, err := os.Stat(filepath.Join(releaseDir, releaseTableName+".parquet")); err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return publicationSummary{}, fmt.Errorf("publication export: %s has no %s.parquet", releaseDir, releaseTableName)
		}
		return publicationSummary{}, fmt.Errorf("read the release table: %w", err)
	}
	if err := os.RemoveAll(publicationDir); err != nil {
		return publicationSummary{}, fmt.Errorf("clear the publication directory %s: %w", publicationDir, err)
	}
	if err := os.MkdirAll(publicationDir, 0o755); err != nil {
		return publicationSummary{}, fmt.Errorf("create the publication directory %s: %w", publicationDir, err)
	}

	summary := publicationSummary{}
	for _, table := range publicationTables {
		tablePath := filepath.Join(releaseDir, table.name+".parquet")
		if _, err := os.Stat(tablePath); err != nil {
			if errors.Is(err, os.ErrNotExist) {
				continue
			}
			return publicationSummary{}, fmt.Errorf("read %s: %w", tablePath, err)
		}
		rows, err := exportPublicationTable(
			tablePath,
			filepath.Join(publicationDir, table.name+".parquet"),
			table.columns,
		)
		if err != nil {
			return publicationSummary{}, err
		}
		summary.tables = append(summary.tables, table)
		if table.name == releaseTableName {
			summary.taskCount = rows
		}
	}

	manifestPath := filepath.Join(releaseDir, "manifest.json")
	if _, err := os.Stat(manifestPath); err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return publicationSummary{}, fmt.Errorf("publication export: %s has no manifest.json", releaseDir)
		}
		return publicationSummary{}, fmt.Errorf("read the release manifest: %w", err)
	}
	if err := writePublicationManifest(
		manifestPath,
		filepath.Join(publicationDir, releaseTableName+".parquet"),
		filepath.Join(publicationDir, "manifest.json"),
	); err != nil {
		return publicationSummary{}, err
	}

	card, err := readOptionalText(filepath.Join(releaseDir, "dataset-card.md"))
	if err != nil {
		return publicationSummary{}, err
	}
	summary.bucket = publicationSizeBucket(summary.taskCount)
	readme := composePublicationReadme(summary.tables, summary.bucket, card)
	if err := os.WriteFile(filepath.Join(publicationDir, "README.md"), []byte(readme), 0o644); err != nil {
		return publicationSummary{}, fmt.Errorf("write the publication README: %w", err)
	}
	if err := syncTree(publicationDir); err != nil {
		return publicationSummary{}, fmt.Errorf("sync the publication directory: %w", err)
	}
	return summary, nil
}

// writePublicationManifest writes the bundle manifest.
//
// The typed release's hash describes a table whose UUID columns are the
// Parquet logical type. The bundle's table renders them as text, so the typed
// hash cannot verify the published bytes. Keep the typed hashes under
// typed_* and make release_table_file_sha256 the bundle's own hash.
func writePublicationManifest(typedManifestPath, publishedReleasePath, outputPath string) error {
	data, err := os.ReadFile(typedManifestPath)
	if err != nil {
		return fmt.Errorf("read the release manifest: %w", err)
	}
	var document map[string]json.RawMessage
	if err := json.Unmarshal(data, &document); err != nil {
		return fmt.Errorf("parse the release manifest: %w", err)
	}
	for typedKey, publishedKey := range map[string]string{
		"release_table_sha256":      "typed_release_table_sha256",
		"release_table_file_sha256": "typed_release_table_file_sha256",
	} {
		value, ok := document[typedKey]
		if !ok {
			continue
		}
		document[publishedKey] = value
		delete(document, typedKey)
	}
	digest, err := fileDigest(publishedReleasePath)
	if err != nil {
		return fmt.Errorf("hash the published release: %w", err)
	}
	encodedDigest, err := json.Marshal(digest)
	if err != nil {
		return fmt.Errorf("encode the published release hash: %w", err)
	}
	document["release_table_file_sha256"] = encodedDigest
	encoded, err := json.MarshalIndent(document, "", "  ")
	if err != nil {
		return fmt.Errorf("encode the publication manifest: %w", err)
	}
	if err := os.WriteFile(outputPath, append(encoded, '\n'), 0o644); err != nil {
		return fmt.Errorf("write the publication manifest: %w", err)
	}
	return nil
}

// fileDigest returns the SHA-256 of one file.
func fileDigest(path string) (string, error) {
	file, err := os.Open(path)
	if err != nil {
		return "", fmt.Errorf("open %s: %w", path, err)
	}
	digest := sha256.New()
	_, copyErr := io.Copy(digest, file)
	closeErr := file.Close()
	if copyErr != nil {
		return "", fmt.Errorf("hash %s: %w", path, copyErr)
	}
	if closeErr != nil {
		return "", fmt.Errorf("close %s: %w", path, closeErr)
	}
	return hex.EncodeToString(digest.Sum(nil)), nil
}

// exportPublicationTable rewrites one release table into the bundle and returns
// its row count.
func exportPublicationTable(tablePath, outputPath string, declared []string) (int, error) {
	releaseFile, err := os.Open(tablePath)
	if err != nil {
		return 0, fmt.Errorf("open %s: %w", tablePath, err)
	}
	defer releaseFile.Close()
	info, err := releaseFile.Stat()
	if err != nil {
		return 0, fmt.Errorf("stat %s: %w", tablePath, err)
	}
	releaseTable, err := parquet.OpenFile(releaseFile, info.Size())
	if err != nil {
		return 0, fmt.Errorf("read the Parquet schema of %s: %w", tablePath, err)
	}
	bundleSchema, columnMap, uuidLeaves, err := publicationSchema(releaseTable.Schema(), declared)
	if err != nil {
		return 0, err
	}

	output, err := os.Create(outputPath)
	if err != nil {
		return 0, fmt.Errorf("create %s: %w", outputPath, err)
	}
	writer := parquet.NewWriter(output, bundleSchema)
	reader := parquet.NewReader(releaseTable)
	defer reader.Close()

	rows := make([]parquet.Row, 64)
	total := 0
	for {
		count, readErr := reader.ReadRows(rows)
		if count > 0 {
			converted := make([]parquet.Row, count)
			for index := range rows[:count] {
				row, err := publicationRow(rows[index], columnMap, uuidLeaves)
				if err != nil {
					_ = writer.Close()
					_ = output.Close()
					return 0, fmt.Errorf("%s: %w", tablePath, err)
				}
				converted[index] = row
			}
			if _, err := writer.WriteRows(converted); err != nil {
				_ = writer.Close()
				_ = output.Close()
				return 0, fmt.Errorf("write %s: %w", outputPath, err)
			}
			total += count
		}
		if errors.Is(readErr, io.EOF) {
			break
		}
		if readErr != nil {
			_ = writer.Close()
			_ = output.Close()
			return 0, fmt.Errorf("read %s: %w", tablePath, readErr)
		}
	}
	if err := writer.Close(); err != nil {
		_ = output.Close()
		return 0, fmt.Errorf("close %s: %w", outputPath, err)
	}
	if err := output.Sync(); err != nil {
		_ = output.Close()
		return 0, fmt.Errorf("sync %s: %w", outputPath, err)
	}
	if err := output.Close(); err != nil {
		return 0, fmt.Errorf("close %s: %w", outputPath, err)
	}
	if int64(total) != releaseTable.NumRows() {
		return 0, fmt.Errorf("publication export: %s read %d of %d rows", tablePath, total, releaseTable.NumRows())
	}
	return total, nil
}

// publicationSchema derives the bundle schema: the declared top-level order,
// every UUID leaf as text, and every other field unchanged.
func publicationSchema(releaseSchema *parquet.Schema, declared []string) (*parquet.Schema, []int, []bool, error) {
	fields := releaseSchema.Fields()
	fieldsByName := make(map[string]parquet.Field, len(fields))
	for _, field := range fields {
		fieldsByName[field.Name()] = field
	}
	ordered := make([]parquet.Field, 0, len(declared))
	declaredNames := make(map[string]struct{}, len(declared))
	for _, name := range declared {
		if _, repeated := declaredNames[name]; repeated {
			return nil, nil, nil, fmt.Errorf("publication export: the declared order repeats column %q", name)
		}
		declaredNames[name] = struct{}{}
		field, ok := fieldsByName[name]
		if !ok {
			return nil, nil, nil, fmt.Errorf("publication export: declared column %q is absent from the table", name)
		}
		ordered = append(ordered, placedField(field))
	}
	undeclared := make([]string, 0, len(fields)-len(ordered))
	for _, field := range fields {
		if _, ok := declaredNames[field.Name()]; !ok {
			undeclared = append(undeclared, field.Name())
		}
	}
	if len(undeclared) > 0 {
		return nil, nil, nil, fmt.Errorf("publication export: table columns %s are not in the declared order", strings.Join(undeclared, ", "))
	}

	bundleSchema := parquet.NewSchema(releaseSchema.Name(), orderedGroup{
		Node:   releaseSchema,
		fields: ordered,
	})
	releasePaths := releaseSchema.Columns()
	bundleSchemaByPath := make(map[string]int, len(bundleSchema.Columns()))
	for index, path := range bundleSchema.Columns() {
		bundleSchemaByPath[columnPathKey(path)] = index
	}
	if len(releasePaths) != len(bundleSchema.Columns()) {
		return nil, nil, nil, fmt.Errorf(
			"publication export: the derived schema has %d columns, the release has %d",
			len(bundleSchema.Columns()), len(releasePaths),
		)
	}

	columnMap := make([]int, len(releasePaths))
	uuidLeaves := make([]bool, len(releasePaths))
	for index, path := range releasePaths {
		mapped, ok := bundleSchemaByPath[columnPathKey(path)]
		if !ok {
			return nil, nil, nil, fmt.Errorf("publication export: the derived schema dropped column %s", strings.Join(path, "."))
		}
		columnMap[index] = mapped
		leaf, ok := releaseSchema.Lookup(path...)
		if !ok {
			return nil, nil, nil, fmt.Errorf("publication export: cannot find column %s in the release schema", strings.Join(path, "."))
		}
		uuidLeaves[index] = isUUIDShape(leaf.Node)
	}
	return bundleSchema, columnMap, uuidLeaves, nil
}

// publicationRow converts one release row: UUID values become canonical text
// and every value is reindexed into the bundle column order.
func publicationRow(row parquet.Row, columnMap []int, uuidLeaves []bool) (parquet.Row, error) {
	converted := make(parquet.Row, len(row))
	for index, value := range row {
		column := value.Column()
		if column < 0 || column >= len(columnMap) {
			return nil, fmt.Errorf("publication export: row value names column %d, the table has %d", column, len(columnMap))
		}
		next := columnMap[column]
		repetition := value.RepetitionLevel()
		definition := value.DefinitionLevel()
		if uuidLeaves[column] && !value.IsNull() {
			identifier, err := uuid.FromBytes(value.ByteArray())
			if err != nil {
				return nil, fmt.Errorf("publication export: column %d holds a non-UUID value: %w", column, err)
			}
			value = parquet.ByteArrayValue([]byte(identifier.String()))
		}
		converted[index] = value.Level(repetition, definition, next)
	}
	sort.SliceStable(converted, func(left, right int) bool {
		return converted[left].Column() < converted[right].Column()
	})
	return converted, nil
}

// orderedGroup is a Parquet group whose fields keep their declared order. The
// library's Group sorts field names, and the release schema's order is part of
// the contract, so the derived schema carries its own group.
type orderedGroup struct {
	parquet.Node
	fields []parquet.Field
}

func (g orderedGroup) String() string {
	names := make([]string, len(g.fields))
	for index, field := range g.fields {
		names[index] = field.Name()
	}
	return "group {" + strings.Join(names, ", ") + "}"
}

func (g orderedGroup) Fields() []parquet.Field { return g.fields }

// orderedField is one named field of an orderedGroup.
type orderedField struct {
	parquet.Node
	name string
}

func (f orderedField) Name() string { return f.name }

func (f orderedField) Value(base reflect.Value) reflect.Value {
	if base.Kind() == reflect.Pointer {
		base = base.Elem()
	}
	if base.Kind() != reflect.Struct {
		return reflect.Value{}
	}
	return base.FieldByName(f.name)
}

// placedField converts one release field and keeps its name.
func placedField(field parquet.Field) parquet.Field {
	return orderedField{Node: convertedShape(field), name: field.Name()}
}

// convertedShape converts every UUID leaf under shape to a text leaf and keeps
// the nesting and repetition exactly as the release wrote them.
func convertedShape(shape parquet.Node) parquet.Node {
	if shape.Leaf() {
		if isUUIDShape(shape) {
			return withRepetition(shape, parquet.String())
		}
		return shape
	}
	fields := shape.Fields()
	ordered := make([]parquet.Field, 0, len(fields))
	for _, field := range fields {
		ordered = append(ordered, placedField(field))
	}
	return withRepetition(shape, orderedGroup{Node: shape, fields: ordered})
}

// withRepetition wraps replacement in the repetition the release shape carries.
func withRepetition(original, replacement parquet.Node) parquet.Node {
	switch {
	case original.Repeated():
		return parquet.Repeated(replacement)
	case original.Optional():
		return parquet.Optional(replacement)
	default:
		return parquet.Required(replacement)
	}
}

// isUUIDShape reports whether a leaf carries the Parquet UUID logical type.
func isUUIDShape(shape parquet.Node) bool {
	if !shape.Leaf() {
		return false
	}
	logical := shape.Type().LogicalType()
	if logical == nil {
		return false
	}
	_, ok := logical.Value.(*format.UUIDType)
	return ok
}

// columnPathKey joins a Parquet column path into a map key.
func columnPathKey(path []string) string { return strings.Join(path, "\x1f") }

// composePublicationReadme writes the dataset card the Hub reads: frontmatter,
// the release card body, and the fixed publication note.
func composePublicationReadme(tables []publicationTable, bucket publicationBucket, card string) string {
	parts := []string{publicationFrontmatter(tables, bucket)}
	if body := publicationCardBody(card); body != "" {
		parts = append(parts, body)
	}
	parts = append(parts, strings.Join([]string{
		"## Publication export",
		"",
		"This bundle is the publication export of the release: the same rows, with two",
		"presentation changes and nothing else.",
		"",
		"- Every identifier that the release stores as the Parquet UUID logical type is",
		"  written here as its canonical text. The Hub's dataset viewer has no dtype for",
		"  the Arrow UUID extension type, so it cannot read the release table itself. The",
		"  transformation is lossless: the text is the same UUID.",
		"- Columns are ordered reader-first: the question and the answer come before",
		"  identifiers and content hashes. The Hub renders columns in schema order.",
		"",
		"Each config is one table. The split name is `rows` on every config because these",
		"tables are not Hugging Face splits; the real `train` / `validation` / `test`",
		"assignment is the `split` column of the `tasks` config.",
		"",
		"The typed release artifacts are not part of this bundle.",
		"",
		"```python",
		"import pyarrow.parquet as pq",
		"",
		`release = pq.read_table("release.parquet")`,
		"```",
	}, "\n"))
	return strings.Join(parts, "\n\n") + "\n"
}

// publicationFrontmatter is the YAML block the Hub reads from README.md.
func publicationFrontmatter(tables []publicationTable, bucket publicationBucket) string {
	lines := []string{
		"---",
		"pretty_name: LongCAD-QA",
		"size_categories:",
		"- " + string(bucket),
		"tags:",
		"- cad",
		"- cadquery",
		"- benchmark",
		"- question-answering",
		"configs:",
	}
	for _, table := range tables {
		lines = append(lines, "- config_name: "+table.configName)
		if table.configName == publicationDefaultName {
			lines = append(lines, "  default: true")
		}
		lines = append(lines,
			"  data_files:",
			"  - split: "+publicationSplit,
			"    path: "+table.name+".parquet",
		)
	}
	lines = append(lines, "---")
	return strings.Join(lines, "\n")
}

// publicationCardBody returns the release card without a frontmatter block of
// its own, so the published frontmatter is the only one.
func publicationCardBody(card string) string {
	if !strings.HasPrefix(card, "---\n") {
		return strings.TrimSpace(card)
	}
	end := strings.Index(card[4:], "\n---\n")
	if end < 0 {
		return strings.TrimSpace(card)
	}
	return strings.TrimSpace(card[4+end+len("\n---\n"):])
}

// readOptionalText reads a text file, returning an empty string when it is absent.
func readOptionalText(path string) (string, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return "", nil
		}
		return "", fmt.Errorf("read %s: %w", path, err)
	}
	return string(data), nil
}

// installPublication replaces the bundle of an already-committed release when
// the new export differs, so a release written before the bundle was added (or
// by an older export version) is brought up to date.
func installPublication(staging, releasePath string) error {
	staged := filepath.Join(staging, publicationDirName)
	stagedDigest, stagedPresent, err := publicationTreeDigest(staged)
	if err != nil {
		return err
	}
	if !stagedPresent {
		return nil
	}
	current := filepath.Join(releasePath, publicationDirName)
	currentDigest, currentPresent, err := publicationTreeDigest(current)
	if err != nil {
		return err
	}
	if currentPresent && currentDigest == stagedDigest {
		return nil
	}
	previous := filepath.Join(filepath.Dir(releasePath), ".previous-publication-"+filepath.Base(releasePath))
	if err := os.RemoveAll(previous); err != nil {
		return fmt.Errorf("clear the previous publication directory: %w", err)
	}
	moved := false
	if currentPresent {
		if err := os.Rename(current, previous); err != nil {
			return fmt.Errorf("move the previous publication directory aside: %w", err)
		}
		moved = true
	}
	if err := os.Rename(staged, current); err != nil {
		if moved {
			_ = os.Rename(previous, current)
		}
		return fmt.Errorf("rename the publication directory into place: %w", err)
	}
	if moved {
		_ = os.RemoveAll(previous)
	}
	return syncTree(releasePath)
}

// publicationTreeDigest hashes every file's relative path and bytes, so two
// bundles are equal exactly when they would upload the same files.
func publicationTreeDigest(directory string) (string, bool, error) {
	info, err := os.Stat(directory)
	if errors.Is(err, os.ErrNotExist) {
		return "", false, nil
	}
	if err != nil {
		return "", false, fmt.Errorf("stat %s: %w", directory, err)
	}
	if !info.IsDir() {
		return "", false, fmt.Errorf("publication export: %s is not a directory", directory)
	}
	digest := sha256.New()
	err = filepath.WalkDir(directory, func(path string, entry os.DirEntry, walkErr error) error {
		if walkErr != nil {
			return walkErr
		}
		if entry.IsDir() {
			return nil
		}
		relative, err := filepath.Rel(directory, path)
		if err != nil {
			return err
		}
		if _, err := digest.Write([]byte(relative + "\x00")); err != nil {
			return err
		}
		file, err := os.Open(path)
		if err != nil {
			return err
		}
		_, copyErr := io.Copy(digest, file)
		closeErr := file.Close()
		if copyErr != nil {
			return copyErr
		}
		if closeErr != nil {
			return closeErr
		}
		_, err = digest.Write([]byte{0})
		return err
	})
	if err != nil {
		return "", false, fmt.Errorf("hash the publication directory %s: %w", directory, err)
	}
	return hex.EncodeToString(digest.Sum(nil)), true, nil
}
