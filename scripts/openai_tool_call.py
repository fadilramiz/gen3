from openai import OpenAI
import os
import json


client = OpenAI(base_url="https://api.groq.com/openai/v1",
                api_key=os.environ["GROQ_API_KEY"])
#MODEL = "openai/gpt-oss-120b"
#MODEL = "openai/gpt-oss-120b"
MODEL = "qwen/qwen3.8-27b"
 

def get_scene_objects(object_name: str):
	scene = {
	    "red_cube_1": {"label": "red_cube", "xyz": [0.45, 0.10, 0.03], "frame": "base_link", "stamp": 1766900000.0},
		f"{object_name}": {"label": object_name, "xyz": [0.45, 0.10, 0.03], "frame": "base_link", "stamp": 1766900000.0}
	}
	return scene[f"{object_name}"]

def get_robot_state():
	return {"home position"}

def move_to_object(object_id, approach):
	result = {"Done"}
	return result

def move_relative(dx, dy, dz):
	result = {"done"}
	return result

def set_gripper(action):
	result = {"done"}
	return result

def go_home():
	result = {"done"}
	return result

def tool(name, desc, props=None, required=None):
    return {"type": "function", "function": {
	   "name": name, "description": desc,
	   "parameters": {"type": "object",
				   "properties": props or {},
				   "required": required or []}}}

num = {"type": "number"}

TOOLS = [
    tool("get_scene_objects",
	    "List object we need with id, label and position (m, base_link).",
	    {"object_name": {"type": "string"}},
	    ["object_name"]),
    tool("move_to_object",
	    "Move to a pre-grasp pose 10 cm from an object.",
	    {"object_name": {"type": "string"},
		"x": num, "y": num, "z": num},
	    ["object_name", "x", "y", "z"]),
    tool("move_relative",
	    "Straight-line Cartesian move in base_link, in metres.",
	    {"dx": num, "dy": num, "dz": num},
	    ["dx", "dy", "dz"]),
    tool("set_gripper",
	    "Open or close the gripper.",
	    {"action": {"type": "string", "enum": ["open", "close"]}},
	    ["action"]),
    tool("go_home", "Return to the safe home pose."),
]


def execute(name, args):          # simulation : le robot ne bouge pas
    if name == "get_scene_objects":
    	arg = json.loads(args)
    	return get_scene_objects(arg["object_name"])
    if name == "move_to_object":
        return {"ok": "position reached"}
    if name == "move_relative":
        return {"ok": True}
    if name == "set_gripper":
        return {"ok": True}
    if name == "go_home":
        return {"ok": True}
        
#request = input("Your request : ")
request = "Take the knife and put it in the red box "
message = [
		{
			"role": "system",
			"content": """You control a robot arm (simulation).
			For now it is just simulation, so value are not exact.
			Call one tool at a time. Start with get_scene_objects.
			use get scene only when you are about to use the object.
			always use move_relative after using move_to for safety of object
			reply DONE without calling a tool.""",
		},
		{
			"role": "user", "content": str(request)
		}]

i = 0

while i<12:
	response = client.chat.completions.create(
		model= MODEL,
		messages = message,
		tools = TOOLS,
		temperature = 0
		)
	r = response.choices[0].message
	#print(r)
	message.append(r.model_dump(exclude_none=True,
               include={"role", "content", "tool_calls"}))


	if r.tool_calls is None:
		break

	tool_id = r.tool_calls[0].id
	tool_name = r.tool_calls[0].function.name
	tool_argument = r.tool_calls[0].function.arguments 
	print(f"\n Tool name : { tool_name}, tool arguments {tool_argument}")
	
	result = execute(tool_name, tool_argument)
	message.append({
		"role": "tool",
		"tool_call_id": tool_id,
		"content": json.dumps(result),
	})
	print("\n")
	print(message)
	print("\n")
	i = i + 1
print(f" In {i} steps")