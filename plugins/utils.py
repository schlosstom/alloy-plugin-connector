def format_metric(plugin_name, name, help_text, type_text, value, labels=None):
    """Returns a single metric as a formatted string."""
    full_help = f"[Custom Exporter | Plugin: {plugin_name}] {help_text}"
    label_str = ""
    if labels:
        label_str = "{" + ",".join([f'{k}="{v}"' for k, v in labels.items()]) + "}"
    
    return f"# HELP {name} {full_help}\n# TYPE {name} {type_text}\n{name}{label_str} {value}"
