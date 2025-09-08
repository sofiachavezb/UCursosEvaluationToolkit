import importlib
import os
import subprocess
import sys
import traceback

class Evaluator:
    """
    Class that runs test cases against student submissions.

    Test cases are imported from the test_cases module, along with a mapping of function names.
    """

    def __init__(
            self, 
            processed_submissions_folder,
            TEST_CASES,
            map_functions,
            map_files):
        """
        Args
        processed_submissions_folder: Path to the folder containing processed student submissions
        TEST_CASES: Dict[str, List[Dict[str, Any]]] Dictionary mapping test names to their test cases
        map_functions: Callable[[List[str]], Dict[str, str]] Function to map student function names
        map_files: Callable[[List[str]], Dict[str, str]] Function to map student file names
        """
        assert os.path.exists(processed_submissions_folder), "Processed submissions folder does not exist"
        
        self.processed_submissions_folder = processed_submissions_folder
        self.TEST_CASES = TEST_CASES
        self.map_functions = map_functions
        self.map_files = map_files

        self.decimals = 3


    def normalize_name(self, name):
        """Clean up filenames for matching"""
        return name.lower().replace('_', '').replace('-', '').replace(' ', '')

    def import_functions_from_file(self, file_path):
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

    def run_program(self, script_path, inputs):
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

    def print_separator(self, symbol):
        """Print a separator line"""
        print(f"{symbol * 40}")

    def test_function_cases(self, test_name, test_cases, file_path):
        """Run all function test cases for a given function"""
        # Import the functions
        student_module = self.import_functions_from_file(file_path)
        if not student_module:
            print(f"❌ Could not import functions from {file_path}")
            return
        
        source_names = [name for name in dir(student_module) if callable(getattr(student_module, name))]
        normalized_names = [self.normalize_name(name) for name in source_names]
        normalized_to_source = {self.normalize_name(name): name for name in source_names}

        # Map functions from the original file
        mapped_normalized_functions=self.map_functions(normalized_names)
        normalized_target_function = mapped_normalized_functions.get(test_name)
        source_target_function = normalized_to_source.get(normalized_target_function)

        if not source_target_function or not hasattr(student_module, source_target_function):
            print(f"❌ Function {source_target_function} not found in {file_path}")
            return
        
        function = getattr(student_module, source_target_function)
        all_passed = True

        # Run tests
        for test_case in test_cases:
            inputs = test_case['inputs']
            if not isinstance(inputs, (list, tuple)):
                inputs = [inputs]
            expected = test_case['expected']
            if not isinstance(expected, (list, tuple)):
                expected = [expected]

            self.print_separator('-')
            print(f"Inputs: {inputs}")

            # Generic error raising support
            if isinstance(expected[0], str) and expected[0].endswith('Error'):
                try:
                    function(*inputs)
                    print(f"❌ Test failed: Expected exception {expected[0]} was not raised.")
                    all_passed = False
                except Exception as e:
                    if type(e).__name__ == expected[0]:
                        print(f"Test passed: Raised expected exception {expected[0]}")
                    else:
                        print(f"❌ Test failed: Raised {type(e).__name__}, expected {expected[0]}")
                        all_passed = False
            else:
                try:
                    outputs = function(*inputs)
                    if expected == [None]:
                        all_passed = None
                    else:
                        if not isinstance(outputs, (list, tuple)):
                            outputs = [outputs]
                        for i, output in enumerate(outputs):
                            if isinstance(output, float):
                                outputs[i] = round(output, self.decimals)
                                expected[i] = round(expected[i], self.decimals)
                        print(f"Outputs: {outputs}")
                        print(f"Expected: {expected}")
                        if outputs == expected:
                            print("Test passed")
                        else:
                            print(f"❌ Test failed")
                            all_passed = False
                except Exception as e:
                    print(f"❌ Error running test for inputs {inputs}: {e}")
                    all_passed = False

        self.print_separator('=')
        if all_passed is None:
            pass
        elif all_passed:
            print(f"✅ All tests passed for {normalized_target_function}")
        else:
            print(f"❌ Some tests failed for {normalized_target_function} ({source_target_function})")
        self.print_separator('=')
        print()

    def test_interactive_program_cases(self, test_name, test_cases, file_path):
        """Run all interactive program test cases for a given program"""
        for test_case in test_cases:
            inputs = test_case['inputs']
            expected = test_case['expected']
            self.print_separator('-')

            result = self.run_program(file_path, inputs)

            print(f"Inputs: {inputs}")
            print(f"Outputs: {result['stdout']}")
            print(f"Expected: {expected}")
            self.print_separator('-')

            if 'error' in result:
                print(f"❌ Error running program:")
                print(result['error'])
                self.print_separator('-')

    def test_student(self, student_dir):
        """Test a single student's submission"""

        student_files = [f for f in os.listdir(student_dir) if f.endswith('.py')]
        normalized_files = [self.normalize_name(f) for f in student_files]
        mapped_files = self.map_files(normalized_files)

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

            if test_type == 'FUNCTION':
                file_name = mapped_files.get(test_name)
                if not file_name:
                    print(f"❌ No file mapped for {test_name}")
                    continue

                self.test_function_cases(test_name, test_cases, file_path)

            elif test_type == 'INTERACTIVE_PROGRAM':
                file_name = mapped_files.get(test_name)
                if not file_name:
                    print(f"❌ No file mapped for {test_name}")
                    continue

                print("Printing of the program output:")
                self.test_interactive_program_cases(test_name, test_cases, file_path)

            else:
                print(f"❌ Unknown test type for {test_name}")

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
                    self.test_student(student_dir)

                else:
                    print(f"{student} is not a directory. Skipping...")

                print(f"\n\n")
                print(f"Continue to next student? Press Enter to continue or anything to repeat.")
                if input() == '':
                    break
                print(f"\n\n")


if __name__ == "__main__":
    _, processed_submissions_folder = sys.argv
    evaluator = Evaluator(processed_submissions_folder)
    evaluator.evaluate_students()