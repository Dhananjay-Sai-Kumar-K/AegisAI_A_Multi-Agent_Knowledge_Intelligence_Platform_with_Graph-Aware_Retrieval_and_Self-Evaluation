from evaluation.metrics import MetricType
from evaluation.judge import judge
import json

def run_evaluation():
    # Sample data
    test_cases = [
        {
            "query": "What is the capital of France?",
            "context": ["Paris is the capital of France.", "France is a country in Europe."],
            "response": "The capital of France is Paris."
        },
         {
            "query": "What is the capital of France?",
            "context": ["Paris is the capital of France.", "France is a country in Europe."],
            "response": "The capital of France is London." # Deliberate error
        }
    ]

    print("Running Evaluation Pipeline...\n")
    
    for i, case in enumerate(test_cases):
        print(f"--- Case {i+1} ---")
        print(f"Query: {case['query']}")
        print(f"Response: {case['response']}")
        
        results = judge.evaluate(
            query=case['query'],
            context=case['context'],
            response=case['response'],
            metrics=[MetricType.FAITHFULNESS, MetricType.RELEVANCE]
        )
        
        for res in results:
            status = "PASSED" if res.passed else "FAILED"
            print(f"[{status}] {res.metric.value}: Score {res.score} - {res.reasoning}")
        print("\n")

if __name__ == "__main__":
    run_evaluation()
