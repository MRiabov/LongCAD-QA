package evaluation

import (
	"fmt"
	"io"
	"os"
	"reflect"

	"github.com/MRiabov/LongCAD-QA/generator/internal/iocontracts"
	"github.com/MRiabov/LongCAD-QA/generator/internal/shared"
	"github.com/parquet-go/parquet-go"
)

// releaseListLayoutSchema is the release row schema for files written with the
// standard three-level Parquet LIST layout (`choices.list.element`). PyArrow
// writes that layout; parquet-go's default struct schema reads the legacy
// two-level layout (`choices.label`) that the generator writes. The release
// reader accepts both so an evaluation can grade a release subset produced by
// a Python tool without rewriting it.
var releaseListLayoutSchema = parquet.SchemaOf(
	iocontracts.ReleaseRow{},
	parquet.StructTag(reflect.StructTag(`parquet:"choices,list"`), "Choices"),
)

// readReleaseTable reads a release table in either list layout.
func readReleaseTable(path string) (iocontracts.ReleaseTable, error) {
	schema, err := releaseFileSchema(path)
	if err != nil {
		return nil, err
	}
	if usesListLayout(schema.Columns()) {
		return readReleaseListLayout(path)
	}
	return shared.ReadParquet[iocontracts.ReleaseRow](path)
}

func releaseFileSchema(path string) (*parquet.Schema, error) {
	file, err := os.Open(path)
	if err != nil {
		return nil, fmt.Errorf("read Parquet %s: %w", path, err)
	}
	defer file.Close()
	info, err := file.Stat()
	if err != nil {
		return nil, fmt.Errorf("read Parquet %s: %w", path, err)
	}
	parquetFile, err := parquet.OpenFile(file, info.Size())
	if err != nil {
		return nil, fmt.Errorf("read Parquet %s: %w", path, err)
	}
	return parquetFile.Schema(), nil
}

// usesListLayout reports whether the choices column is nested under the
// standard `list.element` wrapper rather than the legacy repeated group.
func usesListLayout(columns [][]string) bool {
	for _, column := range columns {
		if len(column) >= 2 && column[0] == "choices" && column[1] == "list" {
			return true
		}
	}
	return false
}

func readReleaseListLayout(path string) (iocontracts.ReleaseTable, error) {
	file, err := os.Open(path)
	if err != nil {
		return nil, fmt.Errorf("read Parquet %s: %w", path, err)
	}
	defer file.Close()
	info, err := file.Stat()
	if err != nil {
		return nil, fmt.Errorf("read Parquet %s: %w", path, err)
	}
	parquetFile, err := parquet.OpenFile(file, info.Size())
	if err != nil {
		return nil, fmt.Errorf("read Parquet %s: %w", path, err)
	}
	reader := parquet.NewGenericReader[iocontracts.ReleaseRow](
		parquetFile,
		releaseListLayoutSchema,
	)
	defer reader.Close()

	rows := make(iocontracts.ReleaseTable, 0, parquetFile.NumRows())
	buffer := make([]iocontracts.ReleaseRow, 256)
	for {
		n, readErr := reader.Read(buffer)
		rows = append(rows, buffer[:n]...)
		if readErr == io.EOF {
			break
		}
		if readErr != nil {
			return nil, fmt.Errorf("read Parquet %s: %w", path, readErr)
		}
	}
	return rows, nil
}
