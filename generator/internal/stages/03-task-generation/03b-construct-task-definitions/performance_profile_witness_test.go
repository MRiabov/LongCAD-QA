package construct_task_definitions

import (
	"os"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
	"testing"

	"github.com/MRiabov/LongCAD-QA/generator/internal/iocontracts"
	"github.com/MRiabov/LongCAD-QA/generator/internal/shared"
)

// TestPerformanceProfileWitnessLoop and BenchmarkPerformanceProfileWitnessLoop are a temporary
// profiling harness. They replay one program's first-round construction
// requests from a saved run against the saved 02c graph, so `-cpuprofile`
// measures the real witness loop and cover search. They write nothing and are
// skipped unless LONGCADQA_PROFILE_RUN names a run directory.
//
// LONGCADQA_PROFILE_SHA selects the program; the default is the program the run
// constructed the most definitions for.

func performanceProfileInputs(tb testing.TB) (Input, ProgramGraph, *graphView, []constructionRequest) {
	tb.Helper()
	runDir := os.Getenv("LONGCADQA_PROFILE_RUN")
	if runDir == "" {
		tb.Skip("LONGCADQA_PROFILE_RUN is not set")
	}
	plan := readPerformanceProfilePlan(tb, runDir)
	ledger, err := readTargetLedger(filepath.Join(runDir, "03a-allocate-task-quotas", "target-ledger.json"))
	if err != nil {
		tb.Fatalf("read ledger: %v", err)
	}
	ledger = coldTargetLedger(ledger, plan)

	definitions := readPerformanceProfileDefinitions(tb, runDir)
	program := performanceProfileProgram(tb, definitions)
	if sha := os.Getenv("LONGCADQA_PROFILE_SHA"); sha != "" {
		program.ProgramSHA256 = sha
		for _, definition := range definitions {
			if definition.ProgramSHA256 == sha {
				program = ProgramGraph{
					ProgramID:                definition.ProgramID,
					ProgramSHA256:            definition.ProgramSHA256,
					CadevolveProgramFamilyID: definition.CadevolveProgramFamilyID,
					Split:                    definition.Split,
				}
				break
			}
		}
	}
	tb.Logf("program %s split %s family %s", program.ProgramSHA256, program.Split, program.CadevolveProgramFamilyID)

	fill := shared.FillBalancePolicy{
		BatchSize:                  1000,
		MaxRounds:                  3,
		AttemptsPerCandidateTask:   10,
		ExpansionsPerCandidateTask: 100000,
		AttemptBudget:              20,
		SearchBudget:               20000,
		ExplorationBudget:          1,
		ProgramAttemptCeiling:      500,
		CellAttemptShare:           0.5,
	}
	requests, _ := scheduleFillBatch(
		plan, &ledger, []ProgramGraph{program}, planCensuses(plan),
		map[capabilityProfileKey]iocontracts.ProgramCapabilityProfile{},
		normalizedFill(fill, plan.CandidateTaskTarget), plan.Seed,
		1_000_000, planMaxStep(plan), runSpend{},
	)
	programRequests := requests[program.ProgramSHA256]
	tb.Logf("requests for the program: %d", len(programRequests))
	if len(programRequests) == 0 {
		tb.Fatalf("the program has no scheduled requests")
	}

	rows := readPerformanceProfileGraphRows(tb, runDir, program.ProgramID)
	graph, err := rows.view(program.ProgramSHA256)
	if err != nil {
		tb.Fatalf("build graph view: %v", err)
	}
	input := Input{
		Plan:                plan,
		Limits:              shared.ConstructionLimits{Candidates: 200, Facts: 1024, Expansions: 20000, Rechecks: 64},
		ConstructionSeed:    plan.Seed,
		ImplementationScope: iocontracts.ScopeP1,
	}
	input.Fill = normalizedFill(fill, plan.CandidateTaskTarget)
	return input, program, graph, programRequests
}

func TestPerformanceProfileWitnessLoop(t *testing.T) {
	input, program, graph, requests := performanceProfileInputs(t)
	pass := newConstructionPass(graph, program, input.Plan, input.ConstructionSeed, 0, input.Limits)
	projected, err := pass.requestProjection(requests[0])
	if err != nil {
		t.Fatalf("project request: %v", err)
	}
	specs, err := pass.factSpecs(projected)
	if err != nil {
		t.Fatalf("fact specs: %v", err)
	}
	facts, err := pass.evaluatedFactSet(projected)
	if err != nil {
		t.Fatalf("fact set: %v", err)
	}
	t.Logf("projection %s/%s/%s: rows %d specs %d facts %d",
		projected.category, projected.meaning, projected.format, projected.size(), len(specs), len(facts))

	bench := testing.Benchmark(func(b *testing.B) {
		for i := 0; i < b.N; i++ {
			if _, err := constructProgramOnGraph(program, input, graph, requests); err != nil {
				b.Fatalf("construct: %v", err)
			}
		}
	})
	t.Logf("one program pass: %s", bench.T)
}

func BenchmarkPerformanceProfileWitnessLoop(b *testing.B) {
	input, program, graph, requests := performanceProfileInputs(b)
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		if _, err := constructProgramOnGraph(program, input, graph, requests); err != nil {
			b.Fatalf("construct: %v", err)
		}
	}
}

func readPerformanceProfilePlan(tb testing.TB, runDir string) iocontracts.TaskQuotaPlan {
	tb.Helper()
	paths, err := filepath.Glob(filepath.Join(runDir, "03a-allocate-task-quotas", "parts", "task-quota-plan-*.parquet"))
	if err != nil || len(paths) == 0 {
		tb.Fatalf("find plan parts: %v", err)
	}
	sort.Slice(paths, func(i, j int) bool {
		return performanceProfilePlanVersion(tb, paths[i]) < performanceProfilePlanVersion(tb, paths[j])
	})
	rows, err := shared.ReadParquet[iocontracts.TaskQuotaPlan](paths[len(paths)-1])
	if err != nil {
		tb.Fatalf("read plan: %v", err)
	}
	if len(rows) != 1 {
		tb.Fatalf("plan part holds %d rows", len(rows))
	}
	return rows[0]
}

func performanceProfilePlanVersion(tb testing.TB, path string) int {
	tb.Helper()
	name := strings.TrimSuffix(filepath.Base(path), ".parquet")
	value := strings.TrimPrefix(name, "task-quota-plan-")
	version, err := strconv.Atoi(value)
	if err != nil {
		tb.Fatalf("parse plan version from %s: %v", path, err)
	}
	return version
}

func readPerformanceProfileDefinitions(tb testing.TB, runDir string) []iocontracts.TaskDefinition {
	tb.Helper()
	paths, err := filepath.Glob(filepath.Join(runDir, "03b-construct-task-definitions", "parts", "*.parquet"))
	if err != nil {
		tb.Fatalf("find definition parts: %v", err)
	}
	var definitions []iocontracts.TaskDefinition
	for _, path := range paths {
		rows, readErr := shared.ReadParquet[iocontracts.TaskDefinition](path)
		if readErr != nil {
			tb.Fatalf("read definitions: %v", readErr)
		}
		definitions = append(definitions, rows...)
	}
	if len(definitions) == 0 {
		tb.Fatalf("no definitions in %s", runDir)
	}
	return definitions
}

// performanceProfileProgram picks the program the run constructed the most definitions
// for, which is the closest stand-in for the slowest witness loop.
func performanceProfileProgram(tb testing.TB, definitions []iocontracts.TaskDefinition) ProgramGraph {
	tb.Helper()
	counts := map[string]int{}
	bySHA := map[string]iocontracts.TaskDefinition{}
	for _, definition := range definitions {
		counts[definition.ProgramSHA256]++
		bySHA[definition.ProgramSHA256] = definition
	}
	var chosen string
	for sha, count := range counts {
		if chosen == "" || count > counts[chosen] {
			chosen = sha
		}
	}
	definition := bySHA[chosen]
	return ProgramGraph{
		ProgramID:                definition.ProgramID,
		ProgramSHA256:            definition.ProgramSHA256,
		CadevolveProgramFamilyID: definition.CadevolveProgramFamilyID,
		Split:                    definition.Split,
	}
}

func readPerformanceProfileGraphRows(tb testing.TB, runDir, programID string) programGraphRows {
	tb.Helper()
	parts, err := filepath.Glob(filepath.Join(runDir, "02c-build-cad-graph", "parts", "shard-*"))
	if err != nil {
		tb.Fatalf("find graph parts: %v", err)
	}
	for _, part := range parts {
		reports, readErr := shared.ReadParquet[iocontracts.GraphCompletenessReport](filepath.Join(part, "completeness.parquet"))
		if readErr != nil {
			continue
		}
		found := false
		for _, report := range reports {
			if report.ProgramID == programID {
				found = true
				break
			}
		}
		if !found {
			continue
		}
		tables, readErr := readGraphTables(part)
		if readErr != nil {
			tb.Fatalf("read graph part %s: %v", part, readErr)
		}
		rows := partitionGraphRows(tables)
		program := rows.program(programID)
		if len(program.nodes) == 0 {
			tb.Fatalf("part %s holds no nodes for %s", part, programID)
		}
		return program
	}
	tb.Fatalf("no 02c part holds %s", programID)
	return programGraphRows{}
}
