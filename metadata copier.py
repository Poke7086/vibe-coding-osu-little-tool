import os
import glob
import tkinter as tk
from tkinter import filedialog, messagebox

def extract_metadata(source_path):
    source_metadata = {}
    source_preview_time = None
    
    with open(source_path, 'r', encoding='utf-8') as src:
        in_metadata_section = False
        in_general_section = False
        
        for line in src:
            line_strip = line.strip()
            if line_strip.startswith("[General]"):
                in_general_section = True
                in_metadata_section = False
                continue
            elif line_strip.startswith("[Metadata]"):
                in_metadata_section = True
                in_general_section = False
                continue
            elif line_strip.startswith("[") and line_strip.endswith("]"):
                in_metadata_section = False
                in_general_section = False
                continue
            
            if in_general_section and ":" in line:
                key, val = line.split(":", 1)
                if key.strip() == "PreviewTime":
                    source_preview_time = val.strip()
            
            if in_metadata_section and ":" in line:
                key, val = line.split(":", 1)
                if key.strip() not in ["BeatmapID", "BeatmapSetID", "Version"]:
                    source_metadata[key.strip()] = val.strip()
                    
    return source_metadata, source_preview_time

def apply_metadata(target_path, source_metadata, source_preview_time):
    updated_lines = []
    with open(target_path, 'r', encoding='utf-8') as tgt:
        in_metadata_section = False
        in_general_section = False
        
        for line in tgt:
            line_strip = line.strip()
            if line_strip.startswith("[General]"):
                in_general_section = True
                in_metadata_section = False
                updated_lines.append(line)
                continue
            elif line_strip.startswith("[Metadata]"):
                in_metadata_section = True
                in_general_section = False
                updated_lines.append(line)
                continue
            elif line_strip.startswith("[") and line_strip.endswith("]"):
                in_metadata_section = False
                in_general_section = False
                updated_lines.append(line)
                continue
            
            if in_general_section and ":" in line:
                key, val = line.split(":", 1)
                if key.strip() == "PreviewTime" and source_preview_time is not None:
                    updated_lines.append(f"PreviewTime: {source_preview_time}\n")
                    continue
            
            if in_metadata_section and ":" in line:
                key, val = line.split(":", 1)
                k_clean = key.strip()
                if k_clean in source_metadata:
                    updated_lines.append(f"{k_clean}:{source_metadata[k_clean]}\n")
                    continue
            
            updated_lines.append(line)

    with open(target_path, 'w', encoding='utf-8') as tgt:
        tgt.writelines(updated_lines)

class OsuCopierApp:
    def __init__(self, root):
        self.root = root
        self.root.title("osu! Metadata Copier")
        self.root.geometry("550x260")
        self.root.resizable(False, False)

        # Source File Selection
        tk.Label(root, text="Source .osu File (The one with correct info):", font=("Arial", 10, "bold")).pack(anchor="w", padx=15, pady=(15, 2))
        self.src_frame = tk.Frame(root)
        self.src_frame.pack(fill="x", padx=15)
        self.src_entry = tk.Entry(self.src_frame, width=50)
        self.src_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        tk.Button(self.src_frame, text="Browse...", command=self.browse_source).pack(side="right")

        # Target Files Selection
        tk.Label(root, text="Target .osu File(s) (The ones to fix):", font=("Arial", 10, "bold")).pack(anchor="w", padx=15, pady=(15, 2))
        self.tgt_frame = tk.Frame(root)
        self.tgt_frame.pack(fill="x", padx=15)
        self.tgt_entry = tk.Entry(self.tgt_frame, width=50)
        self.tgt_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        tk.Button(self.tgt_frame, text="Browse...", command=self.browse_targets).pack(side="right")

        # Action Buttons Frame
        self.btn_frame = tk.Frame(root)
        self.btn_frame.pack(pady=20)

        # Auto Select Button
        self.auto_btn = tk.Button(self.btn_frame, text="Auto-Select Set", font=("Arial", 10), bg="#44aaee", fg="white", command=self.auto_select_targets)
        self.auto_btn.pack(side="left", padx=10, ipady=4, ipadx=10)

        # Main Action Button
        self.run_btn = tk.Button(self.btn_frame, text="Copy Metadata", font=("Arial", 11, "bold"), bg="#ff66aa", fg="white", command=self.process_files)
        self.run_btn.pack(side="left", padx=10, ipady=4, ipadx=15)

        self.source_file = ""
        self.target_files = []

    def browse_source(self):
        file = filedialog.askopenfilename(title="Select Source .osu File", filetypes=[("osu! Beatmap", "*.osu")])
        if file:
            self.source_file = file
            self.src_entry.delete(0, tk.END)
            self.src_entry.insert(0, os.path.basename(file))
            # Run auto-selection instantly to save a click
            self.auto_select_targets()

    def auto_select_targets(self):
        if not self.source_file:
            messagebox.showwarning("Warning", "Please select a source .osu file first so I know which folder to check.")
            return
        
        folder = os.path.dirname(self.source_file)
        # Find all .osu files in that folder
        all_files = glob.glob(os.path.join(folder, "*.osu"))
        
        # Exclude the source file itself from the target pool
        self.target_files = [f for f in all_files if os.path.abspath(f) != os.path.abspath(self.source_file)]
        
        if self.target_files:
            names = ", ".join([os.path.basename(f) for f in self.target_files])
            self.tgt_entry.delete(0, tk.END)
            self.tgt_entry.insert(0, f"[Auto-Selected {len(self.target_files)} maps]: {names}")
        else:
            self.tgt_entry.delete(0, tk.END)
            self.tgt_entry.insert(0, "No other .osu files found in this folder.")

    def browse_targets(self):
        # askopenfilenames allows holding Ctrl/Shift to pick multiple files manually
        files = filedialog.askopenfilenames(title="Select Target .osu File(s)", filetypes=[("osu! Beatmap", "*.osu")])
        if files:
            self.target_files = list(files)
            names = ", ".join([os.path.basename(f) for f in files])
            self.tgt_entry.delete(0, tk.END)
            self.tgt_entry.insert(0, names)

    def process_files(self):
        if not self.source_file:
            messagebox.showerror("Error", "Please select a source .osu file.")
            return
        if not self.target_files:
            messagebox.showerror("Error", "Please select or auto-select at least one target .osu file.")
            return

        try:
            meta, preview = extract_metadata(self.source_file)
            for target in self.target_files:
                fresh_meta = meta.copy() 
                apply_metadata(target, fresh_meta, preview)
            
            messagebox.showinfo("Success", f"Successfully updated metadata across {len(self.target_files)} file(s)!")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = OsuCopierApp(root)
    root.mainloop()
