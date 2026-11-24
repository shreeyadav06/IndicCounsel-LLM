import sys
import os
sys.path.insert(0, os.path.abspath("."))

from blueprint.policy_linter import BlueprintPolicyLinter

def test_audit():
    dataset_path = "data/forge/multiscenario_expand_dataset.jsonl"
    assert os.path.exists(dataset_path), f"Dataset not found at {dataset_path}"
    
    linter = BlueprintPolicyLinter()
    results = linter.audit_batch(dataset_path)
    
    print("\n==============================")
    print("  BLUEPRINT POLICY AUDIT REPORT")
    print("==============================")
    print(f"Total Records Audited : {results['total_records']}")
    print(f"Passed Records        : {results['passed_records']}")
    print(f"Violations Detected   : {results['violations_count']}")
    print(f"Compliance Percentage : {results['compliance_percentage']:.2f}%")
    print("==============================\n")
    
    assert results['total_records'] == 11000, f"Expected 11000 records, got {results['total_records']}"
    assert results['compliance_percentage'] == 100.0, f"Expected 100.0% compliance, got {results['compliance_percentage']}%"
    print("ALL ASSERTIONS PASSED: 100% Policy Compliance Verified!")

if __name__ == "__main__":
    test_audit()
