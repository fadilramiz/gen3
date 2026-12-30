import ollama

def get_scene_objects():
	scene = {
	    "red_cube_1": {"label": "red_cube", "xyz": [0.45, 0.10, 0.03],
				    "frame": "base_link", "stamp": 1766900000.0}
	}
	return scene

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
	    "List visible objects with id, label and position (m, base_link)."),
    tool("get_robot_state",
	    "Get end-effector pose, gripper state and held object."),
    tool("move_to_object",
	    "Move to a pre-grasp pose 10 cm from an object.",
	    {"object_id": {"type": "string"},
		"approach": {"type": "string", "enum": ["top", "side"]}},
	    ["object_id", "approach"]),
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

#request = input("Your request : ")
request = "Take the knife and put it in the red box "
message = [
		{
			"role": "system",
			"content": (
				"NEVER respond with text !"
				"You are a function-calling assistant of a robotics arm."
				"You MUST ALWAYS respond by calling only one tool from the provided list in a good order"
				"Always start by calling the tools get_scene_objects"
				# "NEVER add explanations. "
				#"Only output a tool call with the correct arguments in form of string extracted from the user message."
			),
		},
		{
			"role": "user", "content": str(request)
		}]

i = 0

while i<=5:
	response = ollama.chat(
		model= "llama3.2:1b",
		messages = message,
		tools = TOOLS)

	#print(response)

	if (
	    "message" in response
	    and len(response["message"]["content"]) == 0
	    and "tool_calls" in response["message"]
	    and "function" in response["message"]["tool_calls"][0]
	    and "name" in response["message"]["tool_calls"][0]["function"]
	    and "arguments" in response["message"]["tool_calls"][0]["function"]
	):
		tool_name = response["message"]["tool_calls"][0]["function"]["name"]
		argument = response["message"]["tool_calls"][0]["function"]["arguments"]

		print("\n")
		print(f"The name is {tool_name} and the argument is {argument}")
		message.append({"role": "tool", "tool_name": tool_name,  "content": "executed tool"},)
		print(message)

	i = i + 1
