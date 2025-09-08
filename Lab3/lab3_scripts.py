# Configuration
TEST_CASES = {
    'divisores': {
        'type': 'FUNCTION',
        'test_cases': [
        {
            'inputs': 8, 
            'expected': 4
            },
        {
            'inputs': 2,
            'expected': 2
            },
        {
            'inputs': 1,
            'expected': 1
            },
        {
            'inputs': 0,
            'expected': "AssertionError"
        }
    ]
    },
    'divisoresRango': {
        'type': 'FUNCTION',
        'test_cases': [
        {
            'inputs': [1, 3], 
            'expected': None
            },
        {
            'inputs': [6, 6],
            'expected': None
        },
        {
            'inputs': [7, 6],
            'expected': None
        }
    ]
    }
}

def map_functions(function_names):
    """Maps the normalized function names to their corresponding test cases."""
    divisores_rango = []
    divisores = []

    for name in function_names:
        if 'rango' in name:
            divisores_rango.append(name)
        if 'divisores' in name and 'rango' not in name:
            divisores.append(name)
    if not len(divisores_rango) == 1 or not len(divisores) == 1:
        print("Could not uniquely identify the functions.")
        for i, name in enumerate(function_names):
            print(f"{i+1}. {name}")
        print("Enter the number corresponding to the divisores function, empty for skip:")
        divisores_index = input("Divisores index: ").strip()
        if divisores_index:
            divisores = [function_names[int(divisores_index) - 1]]
        print("Enter the number corresponding to the divisoresRango function, empty for skip:")
        divisores_rango_index = input("DivisoresRango index: ").strip()
        if divisores_rango_index:
            divisores_rango = [function_names[int(divisores_rango_index) - 1]]

    divisores = divisores[0] if len(divisores) == 1 else None
    divisores_rango = divisores_rango[0] if len(divisores_rango) == 1 else None
    print(f"Mapped functions: divisores -> {divisores}, divisoresRango -> {divisores_rango}")
    return {
        'divisores': divisores,
        'divisoresRango': divisores_rango
    }

def map_files(file_names):
    """Maps the normalized file names to their corresponding test cases."""
    if len(file_names) == 1:
        return {
            'divisores': file_names[0],
            'divisoresRango': file_names[0]
        }
    else:        
        for i, name in enumerate(file_names):
            print(f"{i+1}. {name}")
        print("Enter the number corresponding to the function file, empty for skip:")
        function_index = input("Function file index: ").strip()
        if function_index:
            return {
                'divisores': file_names[int(function_index) - 1],
                'divisoresRango': file_names[int(function_index) - 1]
            }
        else:
            return {
                'divisoresRango': None,
                'divisores': None
            }