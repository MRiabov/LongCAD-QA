package validate_and_export_release

import (
	"strings"
	"testing"

	"github.com/google/uuid"

	"github.com/MRiabov/LongCAD-QA/generator/internal/iocontracts"
	"github.com/MRiabov/LongCAD-QA/generator/internal/shared"
)

// writeMarkers writes one completion marker per stage with the given row count.
func writeMarkers(t *testing.T, runDir string, rows map[iocontracts.PipelineStageStem]int64) {
	t.Helper()
	for pipelineStage, rowCount := range rows {
		marker := iocontracts.PipelineStageCompletionMarker{
			PipelineStage:      pipelineStage,
			RowCount:           rowCount,
			Complete:           true,
			PartCount:          1,
			Outputs:            map[string]string{},
			FailurePartsSHA256: nil,
		}
		if err := shared.WritePipelineStageMarker(runDir, marker); err != nil {
			t.Fatalf("write %s marker: %v", pipelineStage, err)
		}
	}
}

// selectionWithReservePassesReconciliation pins the case run0007 hit: 01b
// selects the active 1500, 01c fetches 1499 more reserve rows, and 01d
// normalizes only the active set. Reserve rows are fetched, not normalized, so
// they must not count as entered.
func TestReserveRowsDoNotBreakFailureReconciliation(t *testing.T) {
	runDir := t.TempDir()
	writeMarkers(t, runDir, map[iocontracts.PipelineStageStem]int64{
		iocontracts.Stem01bSelectProgramPool:        1500,
		iocontracts.Stem01cFetchProgramPool:         1950,
		iocontracts.Stem01dNormalizePrograms:        1500,
		iocontracts.Stem02aExtractCadQueryAST:       1500,
		iocontracts.Stem02bExecuteCadQuery:          1500,
		iocontracts.Stem02cBuildCADGraph:            1500,
		iocontracts.Stem03bConstructTaskDefinitions: 0,
		iocontracts.Stem04RenderPromptAndChoices:    0,
	})

	if err := reconcile(Input{RunDir: runDir}, iocontracts.ReleaseTable{}, nil); err != nil {
		t.Fatalf("reconcile: %v", err)
	}
}

// TestRejectionCountedByOccurrenceNotRow pins the collision case: two entering
// units that normalize to one program share a 02b unit and one rejection row,
// whose occurrence_count is 2. The chain must reconcile, so the recorded
// failures are summed by occurrence, not counted by row (failure-record.md
// states repetition lives in occurrence_count).
func TestRejectionCountedByOccurrenceNotRow(t *testing.T) {
	runDir := t.TempDir()
	writeMarkers(t, runDir, map[iocontracts.PipelineStageStem]int64{
		iocontracts.Stem01bSelectProgramPool:        100,
		iocontracts.Stem01cFetchProgramPool:         100,
		iocontracts.Stem01dNormalizePrograms:        100,
		iocontracts.Stem02aExtractCadQueryAST:       100,
		iocontracts.Stem02bExecuteCadQuery:          98,
		iocontracts.Stem02cBuildCADGraph:            98,
		iocontracts.Stem03bConstructTaskDefinitions: 0,
		iocontracts.Stem04RenderPromptAndChoices:    0,
	})
	sha := "0b0c99b33794e091e601a393bbab5c108956635f5d51f4ee48ddff239abdd314"
	failures := []shared.FailureRecord{{
		FailureID:       uuid.New(),
		PipelineStage:   shared.PipelineStage02bExecuteCadquery,
		ProgramID:       "cadqaprog:" + sha,
		InputSHA256:     &sha,
		ReasonCode:      "fingerprint_collision",
		Disposition:     shared.FailureDispositionExtractorGap,
		Detail:          "two faces share a fingerprint",
		OccurrenceCount: 2,
	}}

	if err := reconcile(Input{RunDir: runDir}, iocontracts.ReleaseTable{}, failures); err != nil {
		t.Fatalf("reconcile: %v", err)
	}
	failures[0].OccurrenceCount = 1
	err := reconcile(Input{RunDir: runDir}, iocontracts.ReleaseTable{}, failures)
	if err == nil || !strings.Contains(err.Error(), "failure reconciliation at 02b-execute-cadquery") {
		t.Fatalf("reconcile error = %v, want a reconciliation failure at 02b", err)
	}
}

// TestLostProgramWithoutFailureRowFails stays honest: a pipeline stage that
// really loses a program still has to record it.
func TestLostProgramWithoutFailureRowFails(t *testing.T) {
	runDir := t.TempDir()
	writeMarkers(t, runDir, map[iocontracts.PipelineStageStem]int64{
		iocontracts.Stem01bSelectProgramPool:        1500,
		iocontracts.Stem01cFetchProgramPool:         1950,
		iocontracts.Stem01dNormalizePrograms:        1400,
		iocontracts.Stem02aExtractCadQueryAST:       1400,
		iocontracts.Stem02bExecuteCadQuery:          1400,
		iocontracts.Stem02cBuildCADGraph:            1400,
		iocontracts.Stem03bConstructTaskDefinitions: 0,
		iocontracts.Stem04RenderPromptAndChoices:    0,
	})

	err := reconcile(Input{RunDir: runDir}, iocontracts.ReleaseTable{}, nil)
	if err == nil || !strings.Contains(err.Error(), "failure reconciliation at 01d-normalize-programs") {
		t.Fatalf("reconcile error = %v, want a reconciliation failure at 01d", err)
	}
}
