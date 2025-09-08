# Configuration
TEST_CASES = {
    'fractal': {
        'type': 'function',
        'test_cases': [
        {
            'inputs': [1, 200], 
            'expected': None
            },
        {
            'inputs': [2, 200], 
            'expected': None
            },
        {
            'inputs': [3, 200], 
            'expected': None
            }
        ]
    }
}

def map_functions(function_names):
    """Maps the normalized function names to their corresponding test cases."""
    fractal = []

    for name in function_names:
        if 'fractal' in name:
            fractal.append(name)
    if not len(fractal) == 1:
        for i, name in enumerate(function_names):
            print(f"{i+1}. {name}")
        print("Enter the number corresponding to the fractal function, empty for skip:")
        fractal_index = input("Fractal index: ").strip()
        if fractal_index:
            fractal = function_names[int(fractal_index) - 1]

    return {
        'fractal': fractal[0]
    }

def map_files(file_names):
    """Maps the normalized file names to their corresponding test cases."""
    if len(file_names) == 1:
        return {
            'fractal': file_names[0]
        }
    else:        
        for i, name in enumerate(file_names):
            print(f"{i+1}. {name}")
        print("Enter the number corresponding to the function file, empty for skip:")
        function_index = input("Function file index: ").strip()
        if function_index:
            return {
                'fractal': file_names[int(function_index) - 1]
            }
        else:
            return {
                'fractal': None
            }