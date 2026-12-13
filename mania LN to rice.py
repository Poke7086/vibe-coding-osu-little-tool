import tkinter as tk
from tkinter import filedialog, messagebox
import os

def convert_ln_to_rice():
    # Hide the main window and only show the file dialog
    root = tk.Tk()
    root.withdraw()

    # Prompt user to select a .osu file
    file_path = filedialog.askopenfilename(
        title="Select a .osu file to convert",
        filetypes=[("osu! beatmap", "*.osu")]
    )

    if not file_path:
        return  # Exit if user cancels selection

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        new_lines = []
        in_hit_objects = False
        converted_count = 0

        for line in lines:
            stripped = line.strip()

            # Check if entering the [HitObjects] section
            if stripped == '[HitObjects]':
                in_hit_objects = True
                new_lines.append(line)
                continue
            elif stripped.startswith('[') and stripped.endswith(']'):
                in_hit_objects = False

            # Process objects inside [HitObjects]
            if in_hit_objects and stripped:
                parts = stripped.split(',')
                if len(parts) >= 6:
                    obj_type = int(parts[3])
                    
                    # Check if it is an osu!mania Hold Note (bit 7 is 1, i.e., 128)
                    if obj_type & 128:
                        # Remove the 128 flag and add 1 (convert to normal circle/Rice)
                        new_type = (obj_type & ~128) | 1
                        parts[3] = str(new_type)
                        
                        # Mania LN 6th column format is "endTime:hitSample"
                        # Remove endTime when converting to Rice, keeping only hitSample
                        if ':' in parts[5]:
                            sample_parts = parts[5].split(':', 1)
                            parts[5] = sample_parts[1]
                        
                        line = ','.join(parts) + '\n'
                        converted_count += 1

            new_lines.append(line)

        # Automatically update the difficulty name (Version) to avoid conflicts in-game
        final_lines = []
        for line in new_lines:
            if line.startswith('Version:'):
                version_name = line.split(':', 1)[1].strip()
                final_lines.append(f"Version:{version_name} [No LN]\n")
            else:
                final_lines.append(line)

        # Generate new filename (append [No LN] to the original filename)
        base, ext = os.path.splitext(file_path)
        new_file_path = f"{base} [No LN]{ext}"

        with open(new_file_path, 'w', encoding='utf-8') as f:
            f.writelines(final_lines)

        messagebox.showinfo(
            "Conversion Complete", 
            f"Successfully converted {converted_count} LNs to Rice!\n\nNew file saved to:\n{new_file_path}"
        )

    except Exception as e:
        messagebox.showerror("Error", f"An error occurred during conversion:\n{e}")

if __name__ == "__main__":
    convert_ln_to_rice()
