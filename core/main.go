package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"price-labyrinth/core/engine"
	"price-labyrinth/core/types"
)

func main() {
	simulateFlag := flag.String("simulate", "", "Run a scenario simulation (JSON input file)")
	rulesFlag := flag.String("rules", "", "Run rules from JSON file and print evaluation results")
	flag.Parse()

	e := engine.NewEngine(engine.EngineConfig{
		Tolerance:     0.001,
		MaxIterations: 100,
	})

	if *simulateFlag != "" {
		runSimulation(e, *simulateFlag)
	} else if *rulesFlag != "" {
		runRules(e, *rulesFlag)
	} else {
		fmt.Println("Usage:")
		fmt.Println("  ./simulator -simulate <scenario_json_file>")
		fmt.Println("  ./simulator -rules <rules_json_file>")
	}
}

func runSimulation(e *engine.Engine, scenarioFile string) {
	f, err := os.Open(scenarioFile)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error opening scenario file: %v\n", err)
		os.Exit(1)
	}
	defer f.Close()

	var scenario types.ScenarioInput
	if err := json.NewDecoder(f).Decode(&scenario); err != nil {
		fmt.Fprintf(os.Stderr, "Error decoding scenario JSON: %v\n", err)
		os.Exit(1)
	}

	// For simplicity, we use a hardcoded set of products for the demo.
	// In a real application, these would come from a database or service.
	products := []types.ProductInput{
		{ID: "p1", Name: "Product 1", Category: "Cat1", Cost: 10.0, BasePrice: 20.0, DemandUnits: 100},
		{ID: "p2", Name: "Product 2", Category: "Cat2", Cost: 15.0, BasePrice: 30.0, DemandUnits: 50},
	}

	sim := engine.NewSimulator(e)
	result := sim.RunScenario(scenario, products, nil)

	out, err := json.MarshalIndent(result, "", "  ")
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error encoding result: %v\n", err)
		os.Exit(1)
	}
	fmt.Println(string(out))
}

func runRules(e *engine.Engine, rulesFile string) {
	f, err := os.Open(rulesFile)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error opening rules file: %v\n", err)
		os.Exit(1)
	}
	defer f.Close()

	var rules []types.PricingRule
	if err := json.NewDecoder(f).Decode(&rules); err != nil {
		fmt.Fprintf(os.Stderr, "Error decoding rules JSON: %v\n", err)
		os.Exit(1)
	}

	if err := e.LoadRules(rules); err != nil {
		fmt.Fprintf(os.Stderr, "Error loading rules: %v\n", err)
		os.Exit(1)
	}

	// Again, hardcoded products for demo.
	products := []types.ProductInput{
		{ID: "p1", Name: "Product 1", Category: "Cat1", Cost: 10.0, BasePrice: 20.0, DemandUnits: 100},
		{ID: "p2", Name: "Product 2", Category: "Cat2", Cost: 15.0, BasePrice: 30.0, DemandUnits: 50},
	}
	e.LoadProducts(products)

	outputs, explanations := e.Evaluate()

	result := map[string]interface{}{
		"outputs":     outputs,
		"explanations": explanations,
	}
	out, err := json.MarshalIndent(result, "", "  ")
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error encoding result: %v\n", err)
		os.Exit(1)
	}
	fmt.Println(string(out))
}