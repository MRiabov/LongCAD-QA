package evaluation

import (
	"os"
	"path/filepath"
	"testing"

	"github.com/MRiabov/LongCAD-QA/generator/internal/iocontracts"
	"github.com/parquet-go/parquet-go"
)

// TestReadReleaseTableReadsStandardListLayout covers a release subset written
// by a Python tool: PyArrow nests the choices column under `list.element`,
// while the generator writes the legacy repeated group. The reader must accept
// both so an evaluation can grade a sample without rewriting it.
func TestReadReleaseTableReadsStandardListLayout(t *testing.T) {
	path := filepath.Join(t.TempDir(), "release.parquet")
	writeReleaseWithSchema(t, path, releaseListLayoutSchema, multipleChoiceRow("B"))

	rows, err := readReleaseTable(path)
	if err != nil {
		t.Fatalf("read release: %v", err)
	}
	if len(rows) != 1 {
		t.Fatalf("rows = %d, want 1", len(rows))
	}
	if got := len(rows[0].Choices); got != 5 {
		t.Fatalf("choices = %d, want 5", got)
	}
	if got := rows[0].Choices[1].Label; got != "B" {
		t.Fatalf("second label = %q, want B", got)
	}
}

// TestReadReleaseTableReadsGeneratorLayout keeps the generator's own files on
// the default reader path.
func TestReadReleaseTableReadsGeneratorLayout(t *testing.T) {
	path := filepath.Join(t.TempDir(), "release.parquet")
	writeReleaseWithSchema(t, path, nil, multipleChoiceRow("B"))

	rows, err := readReleaseTable(path)
	if err != nil {
		t.Fatalf("read release: %v", err)
	}
	if len(rows) != 1 || len(rows[0].Choices) != 5 {
		t.Fatalf("rows = %+v", rows)
	}
}

func writeReleaseWithSchema(
	t *testing.T,
	path string,
	schema *parquet.Schema,
	row iocontracts.ReleaseRow,
) {
	t.Helper()
	file, err := os.Create(path)
	if err != nil {
		t.Fatalf("create release: %v", err)
	}
	options := []parquet.WriterOption{}
	if schema != nil {
		options = append(options, schema)
	}
	writer := parquet.NewGenericWriter[iocontracts.ReleaseRow](file, options...)
	if _, err := writer.Write([]iocontracts.ReleaseRow{row}); err != nil {
		t.Fatalf("write release: %v", err)
	}
	if err := writer.Close(); err != nil {
		t.Fatalf("close writer: %v", err)
	}
	if err := file.Close(); err != nil {
		t.Fatalf("close file: %v", err)
	}
}
