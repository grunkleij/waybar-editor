#!/usr/bin/env python3
from flask import Flask, render_template, request, jsonify
import json
from pathlib import Path
import re

app = Flask(__name__)

# --- Data for the Configurator ---

# Default Waybar module configurations with Nerd Font icons.
MODULE_PRESETS = {
    "clock": {
        "format": " {:%H:%M}",
        "tooltip-format": "<big>{:%A, %d %B %Y}</big>",
        "format-alt": " {:%d/%m/%Y}"
    },
    "hyprland/workspaces": {
        "format": "{icon}",
        "format-icons": {
            "default": "",
            "active": ""
        },
        "on-click": "activate"
    },
    "pulseaudio": {
        "format": "{volume}% {icon}",
        "format-muted": " Muted",
        "format-icons": {
            "headphone": "",
            "hands-free": "",
            "headset": "",
            "phone": "",
            "portable": "",
            "car": "",
            "default": ["", "", ""]
        },
        "on-click": "pavucontrol"
    },
    "network": {
        "format-wifi": " {essid} ({signalStrength}%)",
        "format-ethernet": " {ifname}",
        "tooltip-format": "{ipaddr}/{cidr} via {gwaddr}",
        "format-disconnected": "睊 Disconnected"
    },
    "cpu": {
        "format": " {usage}%",
        "tooltip": True,
        "interval": 1
    },
    "memory": {
        "format": " {}%",
        "tooltip": True,
        "interval": 1
    },
    "battery": {
        "states": {
            "warning": 30,
            "critical": 15
        },
        "format": "{capacity}% {icon}",
        "format-charging": "{capacity}% ",
        "format-plugged": "{capacity}% ",
        "format-alt": "{time} {icon}",
        "format-icons": ["", "", "", "", ""]
    },
    "tray": {
        "icon-size": 16,
        "spacing": 10
    }
}

@app.route("/")
def index():
    """Serves the main HTML page and passes module data to it."""
    # CORRECTED LINE: Pass the Python dictionary directly.
    # The |tojson filter in the template will handle conversion.
    return render_template("index.html", presets=MODULE_PRESETS)

@app.route("/save", methods=["POST"])
def save_config():
    """Receives data from the front-end and generates config and style files."""
    try:
        data = request.json
        config_data = data.get("config", {})
        style_data = data.get("styles", {})

        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)

        # --- Generate and save config file ---
        final_config = {}
        final_config["modules-left"] = config_data.get("modulesLeft", [])
        final_config["modules-center"] = config_data.get("modulesCenter", [])
        final_config["modules-right"] = config_data.get("modulesRight", [])
        
        for module_name, module_config in config_data.get("moduleDefinitions", {}).items():
            final_config[module_name] = module_config

        with open(output_dir / "config", "w") as f:
            json.dump(final_config, f, indent=4)

        # --- Generate and save style.css file ---
        css_lines = ["* {", "    /* Set your Nerd Font here */", "    font-family: \"FiraCode Nerd Font\", sans-serif;", "}"]
        
        global_styles = style_data.get("global", {})
        css_lines.append("\nwindow#waybar {")
        if global_styles.get("backgroundColor"):
            css_lines.append(f"    background-color: {global_styles['backgroundColor']};")
        if global_styles.get("color"):
            css_lines.append(f"    color: {global_styles['color']};")
        if global_styles.get("border"):
            css_lines.append(f"    border: {global_styles['border']};")
        if global_styles.get("borderRadius"):
            css_lines.append(f"    border-radius: {global_styles['borderRadius']};")
        css_lines.append("}\n")

        module_styles = style_data.get("modules", {})
        for module_name, styles in module_styles.items():
            css_id = module_name.split('/')[-1]
            css_lines.append(f"#{css_id} {{")
            if styles.get("backgroundColor"):
                css_lines.append(f"    background-color: {styles['backgroundColor']};")
            if styles.get("color"):
                css_lines.append(f"    color: {styles['color']};")
            if styles.get("border"):
                css_lines.append(f"    border: {styles['border']};")
            if styles.get("borderRadius"):
                css_lines.append(f"    border-radius: {styles['borderRadius']}px;")
            if styles.get("padding"):
                css_lines.append(f"    padding: {styles['padding']};")
            if styles.get("margin"):
                css_lines.append(f"    margin: {styles['margin']};")
            css_lines.append("}\n")
            
        with open(output_dir / "style.css", "w") as f:
            f.write("\n".join(css_lines))

        return jsonify({
            "status": "success",
            "message": "Configuration saved to 'output/config' and 'output/style.css'"
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

if __name__ == "__main__":
    app.run(debug=True, port=5001)