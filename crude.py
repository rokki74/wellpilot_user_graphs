import ollama
from open_weather import get_weather_info
from radiii_info import get_geocoding
import asyncio
import time


def get_current_weather(city: str):
    # lat, lon = asyncio.run(get_geocoding(city_name=city))
    # weather = get_weather_info(latitude=lat, longitude=lon)
    
    """Use to get the weather of a city given in the parameters

    Args:
       city (__type__): the name of a city _description_
       
    Returns:
        str: returns a string of the weather information
    """
    
    return f"{city} is currently sunny"

def add_two_numbers(a: int, b:int):
    """takes two numbers adds them up and returns the output

    Args:
        int a (_type_): _description_
        int b (_type_): _description_

    Returns:
        _type_: _description_
    """
    
    return a + b

def add_three_numbers(a: int, b:int, c:int):
    """takes three numbers adds them up and returns the output

    Args:
        int a (_type_): _description_
        int b (_type_): _description_
        int c (_type_): _description_

    Returns:
        int (__type__): returns the sum of a,b and c
    """
    
    return a + b
starter=time.perf_counter()
models=["llama3.2:1b", "gemma3", "qwen2:0.5b"]
def test_model_tool(model: str):
    response = ollama.chat(
    model=model,
    messages=[{'role': 'user', 'content':
        'What is the best way to grow in knowledge?'}],

        # provide a weather checking tool to the model
    tools=[{
    'type': 'function',
    'function': {
        'name': 'get_current_weather',
        'description': 'Get the current weather for a city',
        'parameters': {
        'type': 'object',
        'properties': {
            'city': {
            'type': 'string',
            'description': 'The name of the city',
            },
        },
        'required': ['city'],
        },
    },
    },
    {
    'type': 'function',
    'function': {
        'name': 'add_two_numbers',
        'description': 'Get the sum of two integer numbers',
        'parameters': {
        'type': 'object',
        'properties': {
            'a': {
            'type': 'int',
            'description': 'an integer value',
            },
            'b': {
            'type': 'int',
            'description': 'an integer value',
            },
        },
        'required': ['a', 'b'],
        },
    },
    },
    {
    'type': 'function',
    'function': {
        'name': 'add_two_numbers',
        'description': 'Get the sum of three integer numbers',
        'parameters': {
        'type': 'object',
        'properties': {
            'a': {
            'type': 'int',
            'description': 'an integer value',
            },
            'b': {
            'type': 'int',
            'description': 'an integer value',
            },
            'b': {
            'type': 'int',
            'description': 'an integer value',
            },
        },
        'required': ['a', 'b', 'c'],
        },
    },
    },
    ],
    
    )
    endtime=time.perf_counter()
    time_taken=endtime - starter
    print("="*100)
    print(f"RESPONSE FROM THE MODEL: {model} It took {time_taken}")
    print(response['message'])
    print("="*100)
    
    
def main():
    for mdl in models:
        try: 
          test_model_tool(model=mdl)
        except Exception as e:
            print(f"Error occurred!, {e}")
        
        
if __name__ == "__main__":
    main()