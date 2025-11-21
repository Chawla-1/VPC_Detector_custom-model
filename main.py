from output_format import convert_to_custom_format

final_json = convert_to_custom_format(components, connections)
print(final_json)

# Optional: save to file
with open("output.json", "w") as f:
    f.write(final_json)
