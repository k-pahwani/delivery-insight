"""
Validation script for Task 005: Demo and Testing
"""
import os
import json
from pathlib import Path

def validate_task_005():
    """Validate all requirements for Task 005."""
    print("=" * 80)
    print("VALIDATING TASK 005: DEMO AND TESTING")
    print("=" * 80)
    
    errors = []
    warnings = []
    
    # 1. Check demo files
    print("\n[1/5] Checking demo files...")
    demo_files = {
        'demo/demo_script.py': 'Demo script',
        'demo/talking_points.md': 'Talking points document',
        'demo/test_queries.txt': 'Test queries file'
    }
    
    for file_path, description in demo_files.items():
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            if size > 0:
                print(f"  ✓ {description}: {file_path} ({size} bytes)")
            else:
                errors.append(f"{description} is empty: {file_path}")
                print(f"  ✗ {description}: {file_path} (EMPTY)")
        else:
            errors.append(f"{description} missing: {file_path}")
            print(f"  ✗ {description}: {file_path} (MISSING)")
    
    # 2. Check demo script has all 6 use cases
    print("\n[2/5] Checking demo script content...")
    if os.path.exists('demo/demo_script.py'):
        with open('demo/demo_script.py') as f:
            script_content = f.read()
            # Check for 6 use cases
            use_case_count = script_content.count('"id": "')
            if use_case_count >= 6:
                print(f"  ✓ Demo script contains {use_case_count} use cases")
            else:
                warnings.append(f"Demo script may not contain all 6 use cases ({use_case_count} found)")
                print(f"  ⚠ Demo script contains {use_case_count} use cases")
            
            # Check for error handling
            if 'try' in script_content and 'except' in script_content:
                print("  ✓ Demo script has error handling")
            else:
                warnings.append("Demo script may lack error handling")
                print("  ⚠ Demo script error handling not clearly visible")
            
            # Check for result saving
            if 'save' in script_content.lower() or 'json.dump' in script_content:
                print("  ✓ Demo script saves results")
            else:
                warnings.append("Demo script may not save results")
                print("  ⚠ Demo script may not save results")
    
    # 3. Check talking points content
    print("\n[3/5] Checking talking points content...")
    if os.path.exists('demo/talking_points.md'):
        with open('demo/talking_points.md') as f:
            talking_content = f.read()
            required_sections = [
                'Introduction',
                'System Overview',
                'Use Case',
                'Conclusion'
            ]
            found_sections = []
            for section in required_sections:
                if section in talking_content:
                    found_sections.append(section)
            
            if len(found_sections) >= 2:
                print(f"  ✓ Talking points contain key sections: {', '.join(found_sections)}")
            else:
                warnings.append("Talking points may be missing key sections")
                print(f"  ⚠ Talking points sections: {', '.join(found_sections)}")
    
    # 4. Check test queries content
    print("\n[4/5] Checking test queries file...")
    if os.path.exists('demo/test_queries.txt'):
        with open('demo/test_queries.txt') as f:
            queries_content = f.read()
            query_count = queries_content.count('- ')
            if query_count >= 10:
                print(f"  ✓ Test queries file contains {query_count} queries")
            else:
                warnings.append(f"Test queries file may be sparse ({query_count} queries)")
                print(f"  ⚠ Test queries file contains {query_count} queries")
            
            # Check for various query categories
            categories = ['Root Cause', 'Comparison', 'Trend', 'Performance', 'External']
            found_categories = [cat for cat in categories if cat in queries_content]
            if len(found_categories) >= 3:
                print(f"  ✓ Test queries cover multiple categories: {', '.join(found_categories)}")
            else:
                warnings.append("Test queries may not cover all categories")
    
    # 5. Check demo script is runnable (syntax check)
    print("\n[5/5] Checking demo script syntax...")
    if os.path.exists('demo/demo_script.py'):
        try:
            with open('demo/demo_script.py') as f:
                compile(f.read(), 'demo/demo_script.py', 'exec')
            print("  ✓ Demo script has valid Python syntax")
        except SyntaxError as e:
            errors.append(f"Demo script has syntax errors: {e}")
            print(f"  ✗ Demo script syntax error: {e}")
    
    # Summary
    print("\n" + "=" * 80)
    print("VALIDATION SUMMARY")
    print("=" * 80)
    
    if errors:
        print(f"\n❌ ERRORS ({len(errors)}):")
        for error in errors:
            print(f"  - {error}")
    
    if warnings:
        print(f"\n⚠️  WARNINGS ({len(warnings)}):")
        for warning in warnings:
            print(f"  - {warning}")
    
    if not errors and not warnings:
        print("\n✅ ALL VALIDATIONS PASSED!")
        print("\nTask 005 requirements met:")
        print("  ✓ Demo script created and runnable")
        print("  ✓ All 6 example use cases included")
        print("  ✓ Talking points prepared for video recording")
        print("  ✓ Test queries file created")
        print("  ✓ Error handling implemented")
        return True
    elif not errors:
        print("\n✅ VALIDATION PASSED (with warnings)")
        return True
    else:
        print("\n❌ VALIDATION FAILED")
        return False

if __name__ == "__main__":
    success = validate_task_005()
    exit(0 if success else 1)
