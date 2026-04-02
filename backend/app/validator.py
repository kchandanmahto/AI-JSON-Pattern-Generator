def validate_input(template):
    # Must be dict
    if not isinstance(template, dict):
        return False

    # Should not be empty
    if not template:
        return False

    # Keys must be string
    for key in template.keys():
        if not isinstance(key, str):
            return False

    return True


def validate_output(output, template):

    # Must be dict
    if not isinstance(output, dict):
        return False

    # Keys must match exactly
    if set(output.keys()) != set(template.keys()):
        return False

    # Optional: type check (basic safety)
    for key in template:
        if key not in output:
            return False

    return True