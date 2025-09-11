import importlib
import os
import subprocess
import sys
import traceback
from typing import Any, Callable, Dict, List
class Evaluator:
    """
    Class that runs test cases against student submissions.

    Test cases are imported from the test_cases module, along with a mapping of function names.
    """

    def __init__(
            self, 
            processed_submissions_folder: str|os.PathLike,
            test_cases: Dict[str, List[Dict[str, Any]]],
            map_functions: Callable[[List[str]], Dict[str, str]],
            map_files: Callable[[List[str]], Dict[str, str]],
            message_header: str = None,
            message_footer: str = None,
            message_header_options: List[str] = None,
            message_footer_options: List[str] = None,
            custom_test_feedback: bool = False,
            custom_general_feedback: bool = False,

            floating_point_precision: int = 3):
        """
        Args
        processed_submissions_folder: Path to the folder containing processed student submissions
        test_cases: Dict[str, List[Dict[str, Any]]] Dictionary mapping test names to their test cases
        map_functions: Callable[[List[str]], Dict[str, str]] Function to map student function names
        map_files: Callable[[List[str]], Dict[str, str]] Function to map student file names
        message_header: Optional header message to add before the generated student evaluation report
        message_footer: Optional footer message to add after the generated student evaluation report
        message_header_options: List of options for the header message
        message_footer_options: List of options for the footer message
        add_custom_messages: Whether to add custom messages to the evaluation report
        """
        assert os.path.exists(processed_submissions_folder), "Processed submissions folder does not exist"
        
        self.processed_submissions_folder = processed_submissions_folder
        self.test_cases = test_cases
        self.map_functions = map_functions
        self.map_files = map_files

        self.message_header = message_header
        self.message_footer = message_footer
        self.message_header_options = message_header_options
        self.message_footer_options = message_footer_options
        self.custom_test_feedback = custom_test_feedback
        self.custom_general_feedback = custom_general_feedback
        self.floating_point_precision = floating_point_precision


    def normalize_string(self, string:str) -> str:
        """Clean up filenames and function names for matching"""
        return string.lower().replace('_', '').replace('-', '').replace(' ', '')

    def import_functions_from_file(self, file_path: str|os.PathLike):
        """Dynamically import all functions from a given file"""
        #print(f"Importing functions from {file_path}")
        spec = importlib.util.spec_from_file_location("student_module", file_path)
        student_module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(student_module)
            return student_module
        except Exception as e:
            print(f"Error importing {file_path}: {e}")
            traceback.print_exc()
            return None

    def execute_script(self, script_path: str|os.PathLike, inputs: List[str]) -> Dict[str, Any]:
        """Run a Python script with inputs and capture output"""
        inputs = [str(input) for input in inputs]
        input_str = '\n'.join(inputs) + '\n'
        
        try:
            result = subprocess.run(
                [sys.executable, script_path],
                input=input_str.encode(),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=5
            )
            return {
                'stdout': result.stdout.decode('utf-8', errors='replace').strip(),
                'stderr': result.stderr.decode('utf-8', errors='replace').strip(),
                'returncode': result.returncode
            }
        except Exception as e:
            return {'error': str(e)}

    def print_separator(self, symbol: str):
        """Print a separator line"""
        print(f"{symbol * 40}")

    def import_test_functions_from_module(self, test_name: str, file_path: str|os.PathLike):
        """Import and return the target function from the student's module"""

        student_module = self.import_functions_from_file(file_path)
        if not student_module:
            print(f"❌ Could not import functions from {file_path}")
            return None
        
        source_code_function_names = [name for name in dir(student_module) if callable(getattr(student_module, name))]
        normalized_function_names = [self.normalize_string(name) for name in source_code_function_names]
        normalized_to_source_code = {self.normalize_string(name): name for name in source_code_function_names}

        # Map functions from the original file
        mapped_normalized_functions=self.map_functions(normalized_function_names)
        normalized_target_function = mapped_normalized_functions.get(test_name)
        source_target_function = normalized_to_source_code.get(normalized_target_function)

        if not source_target_function or not hasattr(student_module, source_target_function):
            print(f"❌ Function {source_target_function} not found in {file_path}")
            return None
        
        return getattr(student_module, source_target_function)

    def evaluate_expected_error(self, function: Callable, inputs: List[Any], expected:str)-> bool:
        """Evaluate a function expected to raise an error"""
        try:
            function(*inputs)
            print(f"❌ Test failed: Expected exception {expected[0]} was not raised.")
            return False
        except Exception as e:
            if expected == 'AnyError':
                print(f"Test passed: code raised exception: {e}")
                return True
            if type(e).__name__ == expected:
                print(f"Test passed: code raised exception: {e}")
                return True
            else:
                print(f"❌ Test failed: Raised {e}, expected {expected}")
                return False
            
    def compare_output_to_expected(self, output: Any, expected: Any) -> bool:
        """Compare a single output value to the expected value, handling floats"""
        if expected is None:
            return output is None
        
        if output is None:
            return False
        
        if isinstance(expected, (float, int)):
            if isinstance(output, (float, int)):
                return round(output, self.floating_point_precision) == round(expected, self.floating_point_precision)
            else:
                return False
        
        if isinstance(expected, (list, tuple)):
            if not isinstance(output, (list, tuple)) or len(output) != len(expected):
                return False
            return all(self.compare_output_to_expected(o, e) for o, e in zip(output, expected))
        
        return output == expected

    def test_function(self, test_name: str, test_cases: List[Dict[str, Any]], file_path: str|os.PathLike)-> Tuple[List[int|float], int|float, List[str]]:
        """Run all function test cases for a given function"""

        function = self.import_test_functions_from_module(test_name, file_path)
        all_passed = True

        scores = []
        messages = []
        max_total_score = 0
        # Run tests
        for test_case in test_cases:
            inputs = test_case['inputs']
            if not isinstance(inputs, (list, tuple)):
                inputs = [inputs]
            expected = test_case['expected']

            max_score = test_case.get('score', 1)
            max_total_score += max_score
            message_ok = test_case.get('message_ok', None)
            message_fail = test_case.get('message_fail', None)

            self.print_separator('-')
            print(f"Inputs: {inputs}")

            # Generic error raising support
            if isinstance(expected, str) and expected.endswith('Error'):
                if self.evaluate_expected_error(function, inputs, expected):
                    print("Test passed")
                    scores.append(max_score)
                else:
                    if message_fail:
                        messages.append(message_fail)
                    all_passed = False
            else:
                try:
                    output = function(*inputs)
                    print(f"Outputs: {output}")
                    print(f"Expected: {expected}")
                    if self.compare_output_to_expected(output, expected):
                        messages.append(message_ok)
                        scores.append(max_score)
                    else:
                        print(f"❌ Test failed, expected {expected}, got {output}")
                        messages.append(message_fail)
                        scores.append(0)
                        all_passed = False

                except Exception as e:
                    print(f"❌ Error running test for inputs {inputs}: {e}")
                    all_passed = False

        self.print_separator('=')
        if all_passed is None:
            pass
        elif all_passed:
            print(f"✅ All tests passed for {test_name}")
        else:
            print(f"❌ Some tests failed for {test_name}")
        self.print_separator('=')
        print()
        if all(message is None for message in messages):
            messages = None
        return scores, max_total_score, messages

    def test_interactive_program(self, test_name, test_cases, file_path):
        """Run all interactive program test cases for a given program"""
        messages = []
        scores = []
        max_total_score = 0
        for test_case in test_cases:
            
            inputs = test_case['inputs']
            expected = test_case['expected']
            max_score = test_case.get('score', None)
            message_ok = test_case.get('message_ok', None)
            message_fail = test_case.get('message_fail', None)

            self.print_separator('-')

            result = self.execute_script(file_path, inputs)

            print(f"Inputs: {inputs}")
            print(f"Outputs: {result['stdout']}")
            print(f"Expected: {expected}")
            self.print_separator('-')

            if 'error' in result:
                print(f"❌ Error running program:")
                print(result['error'])
                self.print_separator('-')
            print()
            if max_score:
                print(f"Max score for this test: {max_score}")
                score = input("Enter score or press Enter to default to maximum: ")
                if not score.strip():
                    score = max_score
                else:
                    score = float(score)
                scores.append(score)
                max_total_score += max_score
                if score == max_score and message_ok:
                    messages.append(message_ok)
                elif score < max_score and message_fail:
                    messages.append(message_fail)

        return scores, max_total_score, messages
                

    def evaluate_student(self, student_dir)-> Tuple[Dict[str, int|float], Dict[str, int|float], Dict[str, List[str]]]:
        """Test a single student's submission"""

        student_files = [f for f in os.listdir(student_dir) if f.endswith('.py')]
        normalized_files = [self.normalize_string(f) for f in student_files]
        mapped_files = self.map_files(normalized_files)

        tests_scores = {}
        tests_max_scores = {}
        tests_messages = {}
        
        for test_name, test_info in self.TEST_CASES.items():
            
            print()
            self.print_separator('=')
            print(f"Testing {test_name}")
            self.print_separator('=')
            
            test_type = test_info['type']
            test_cases = test_info['test_cases']
            mapped_name = mapped_files[test_name] # Normalized file name

            if not mapped_name:
                print(f"❌ No file mapped for {test_name}")
                continue
            
            idx = normalized_files.index(mapped_name)
            original_file_name = student_files[idx]
            file_path = os.path.join(student_dir, original_file_name)

            file_name = mapped_files.get(test_name)
            if not file_name:
                print(f"❌ No file mapped for {test_name}")
                continue

            if test_type == 'FUNCTION':
                scores, max_total_score, messages = self.test_function(test_name, test_cases, file_path)

            elif test_type == 'INTERACTIVE_PROGRAM':
                scores, max_total_score, messages = self.test_interactive_program(test_name, test_cases, file_path)

            else:
                print(f"❌ Unknown test type for {test_name}")
            
            print()
            print(f"Got {scores} out of {max_total_score} for {test_name}")

            if self.custom_test_feedback:
                test_feedback = input(f"Enter feedback for {test_name} (or press Enter to skip): ").strip()
                if test_feedback:
                    messages.append(test_feedback)
                    
            tests_scores[test_name] = scores
            tests_max_scores[test_name] = max_total_score
            tests_messages[test_name] = messages

        return tests_scores, tests_max_scores, tests_messages
    
    def generate_report(self, tests_scores: Dict[str, int|float], tests_max_scores: Dict[str, int|float], tests_messages: Dict[str, List[str]]) -> str:
        """Generate a report string for a student's evaluation"""
        report_lines = []
        total_score = 0
        total_max_score = 0
        print(f"Generating report. The student got the following scores:")
        for test_name in tests_scores:
            
            max_score = tests_max_scores[test_name]
    
            if max_score is not None:
                total_max_score += max_score        
                obtained_score = sum(tests_scores[test_name])
                total_score += obtained_score 
                text = f"{test_name}: {obtained_score}/{max_score}"
                report_lines.append(text)
                print(text)
            else:
                report_lines.append(f"{test_name}")

            messages = tests_messages[test_name]
            for message in messages:
                if message:
                    print(f"{message}")
                    report_lines.append(f"{message}")
            
            report_lines.append("")

        header = []
        if self.message_header:
            header.append(self.message_header)

        if self.message_header_options:
            print(f"Available header options:")
            for i, option in enumerate(self.message_header_options):
                print(f"{i+1}. {option}")
            options = input("Enter the numbers of the options to include in the header, separated by spaces (or press Enter to skip): ")
            if options.strip():
                selected_indices = [int(x)-1 for x in options.split() if x.isdigit() and 0 < int(x) <= len(self.message_header_options)]
                for index in selected_indices:
                    header.append(self.message_header_options[index])

        general_feedback = []
        if self.custom_general_feedback:
            general_feedback = input("Enter general feedback to include in the report (or press Enter to skip): ").strip()
            if general_feedback:
                general_feedback = [general_feedback]
        footer = []
        if self.message_footer:
            footer.append(self.message_footer)
        if self.message_footer_options:
            print(f"Available footer options:")
            for i, option in enumerate(self.message_footer_options):
                print(f"{i+1}. {option}")
            options = input("Enter the numbers of the options to include in the footer, separated by spaces (or press Enter to skip): ")
            if options.strip():
                selected_indices = [int(x)-1 for x in options.split() if x.isdigit() and 0 < int(x) <= len(self.message_footer_options)]
                for index in selected_indices:
                    footer.append(self.message_footer_options[index])

        score = [f"\nTotal : {total_score}/{total_max_score}\n"]

        report = "\n".join(header + report_lines + general_feedback + score + footer)
        return report

    def evaluate_students(
            self,
            start_index=0,
            start_name=None,
            end_index=None,
            end_name=None
            ):
        print(f"Evaluating students in {self.processed_submissions_folder}")
        print()
        for i, student in enumerate(os.listdir(self.processed_submissions_folder)):
            if start_index and i < start_index:
                continue
            if end_index and i > end_index:
                break
            if start_name and student < start_name:
                continue
            if end_name and student > end_name:
                break
            print("")
            while True:
                self.print_separator('#')
                print(f"Evaluating {student}")
                self.print_separator('#')

                student_dir = os.path.join(self.processed_submissions_folder, student)

                if os.path.isdir(student_dir):
                    tests_scores, tests_max_scores, tests_messages = self.evaluate_student(student_dir)

                else:
                    print(f"{student} is not a directory. Skipping...")

                print(f"\n\n")
                report = self.generate_report(tests_scores, tests_max_scores, tests_messages)
                if report:
                    print(report)

                print(f"Continue to next student? Press Enter to continue or anything to repeat.")
                if input() == '':
                    break
                print(f"\n\n")


if __name__ == "__main__":
    _, processed_submissions_folder = sys.argv
    evaluator = Evaluator(processed_submissions_folder)
    evaluator.evaluate_students()