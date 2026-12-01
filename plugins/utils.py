def print_metric(plugin_name, name, help_text, type_text, value, labels=None):
    """Prints a single metric in Prometheus format ensuring strict order, with plugin context."""
    full_help = f"[Custom Exporter | Plugin: {plugin_name}] {help_text}"
    print(f'# HELP {name} {full_help}')
    print(f'# TYPE {name} {type_text}')
    label_str = ""
    if labels:
        label_str = "{" + ",".join([f'{k}="{v}"' for k, v in labels.items()]) + "}"
    print(f"{name}{label_str} {value}")
