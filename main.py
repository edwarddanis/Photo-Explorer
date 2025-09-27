import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from pathlib import Path
import threading


class PhotoExplorer:
    def __init__(self, root):
        self.root = root
        self.root.title("Photo Explorer")
        self.root.geometry("600x500")

        self.selected_directory = tk.StringVar()
        self.subdirectories = []
        self.subdirectory_vars = {}

        self.photo_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif', '.webp', '.svg', '.raw', '.cr2', '.nef', '.arw', '.dng'}

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Directory selection
        ttk.Label(main_frame, text="Select Directory:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))

        dir_frame = ttk.Frame(main_frame)
        dir_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Entry(dir_frame, textvariable=self.selected_directory, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E))
        ttk.Button(dir_frame, text="Browse", command=self.browse_directory).grid(row=0, column=1, padx=(5, 0))

        dir_frame.columnconfigure(0, weight=1)

        # Subdirectories selection
        ttk.Label(main_frame, text="Select Subdirectories to Search:").grid(row=2, column=0, sticky=tk.W, pady=(10, 5))

        # Scrollable frame for subdirectories
        self.subdirs_frame = ttk.Frame(main_frame)
        self.subdirs_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        canvas = tk.Canvas(self.subdirs_frame, height=200)
        scrollbar = ttk.Scrollbar(self.subdirs_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        self.subdirs_frame.columnconfigure(0, weight=1)
        self.subdirs_frame.rowconfigure(0, weight=1)

        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=(10, 0))

        ttk.Button(button_frame, text="Select All", command=self.select_all_subdirs).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(button_frame, text="Deselect All", command=self.deselect_all_subdirs).grid(row=0, column=1, padx=(0, 5))
        ttk.Button(button_frame, text="Search Photos", command=self.search_photos).grid(row=0, column=2, padx=(10, 0))

        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

    def browse_directory(self):
        directory = filedialog.askdirectory()
        if directory:
            self.selected_directory.set(directory)
            self.load_subdirectories()

    def load_subdirectories(self):
        directory = self.selected_directory.get()
        if not directory or not os.path.exists(directory):
            return

        # Clear previous subdirectories
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        self.subdirectories = []
        self.subdirectory_vars = {}

        try:
            # Add the main directory
            self.subdirectories.append(directory)
            var = tk.BooleanVar(value=True)
            self.subdirectory_vars[directory] = var
            ttk.Checkbutton(self.scrollable_frame, text=f"[ROOT] {os.path.basename(directory)}",
                          variable=var).grid(row=0, column=0, sticky=tk.W, pady=1)

            # Add subdirectories
            row = 1
            for root, dirs, files in os.walk(directory):
                for dir_name in dirs:
                    subdir_path = os.path.join(root, dir_name)
                    relative_path = os.path.relpath(subdir_path, directory)
                    self.subdirectories.append(subdir_path)
                    var = tk.BooleanVar(value=True)
                    self.subdirectory_vars[subdir_path] = var
                    ttk.Checkbutton(self.scrollable_frame, text=relative_path,
                                  variable=var).grid(row=row, column=0, sticky=tk.W, pady=1)
                    row += 1
        except PermissionError:
            messagebox.showerror("Error", "Permission denied accessing some directories.")

    def select_all_subdirs(self):
        for var in self.subdirectory_vars.values():
            var.set(True)

    def deselect_all_subdirs(self):
        for var in self.subdirectory_vars.values():
            var.set(False)

    def search_photos(self):
        if not self.selected_directory.get():
            messagebox.showwarning("Warning", "Please select a directory first.")
            return

        selected_dirs = [path for path, var in self.subdirectory_vars.items() if var.get()]

        if not selected_dirs:
            messagebox.showwarning("Warning", "Please select at least one directory to search.")
            return

        # Start search in a separate thread to prevent GUI freezing
        threading.Thread(target=self.perform_search, args=(selected_dirs,), daemon=True).start()

    def perform_search(self, selected_dirs):
        photo_files = []

        for directory in selected_dirs:
            try:
                for file_path in Path(directory).iterdir():
                    if file_path.is_file() and file_path.suffix.lower() in self.photo_extensions:
                        photo_files.append(str(file_path))
            except PermissionError:
                continue

        # Sort the results
        photo_files.sort()

        # Show results in new window
        self.root.after(0, lambda: self.show_results(photo_files))

    def show_results(self, photo_files):
        results_window = ResultsWindow(self.root, photo_files)


class ResultsWindow:
    def __init__(self, parent, photo_files):
        self.photo_files = photo_files

        self.window = tk.Toplevel(parent)
        self.window.title(f"Photo Search Results - {len(photo_files)} photos found")
        self.window.geometry("800x600")

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Results label
        ttk.Label(main_frame, text=f"Found {len(self.photo_files)} photos:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))

        # Results listbox with scrollbar
        list_frame = ttk.Frame(main_frame)
        list_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        self.listbox = tk.Listbox(list_frame)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)

        for photo_file in self.photo_files:
            self.listbox.insert(tk.END, photo_file)

        self.listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        # Export button
        ttk.Button(main_frame, text="Export to Text File", command=self.export_results).grid(row=2, column=0, pady=(5, 0))

        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        self.window.columnconfigure(0, weight=1)
        self.window.rowconfigure(0, weight=1)

    def export_results(self):
        if not self.photo_files:
            messagebox.showinfo("Info", "No photos to export.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Save photo list as..."
        )

        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"Photo Search Results - {len(self.photo_files)} photos found\n")
                    f.write("=" * 50 + "\n\n")
                    for photo_file in self.photo_files:
                        f.write(photo_file + "\n")

                messagebox.showinfo("Success", f"Results exported to {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export file: {str(e)}")


def main():
    root = tk.Tk()
    app = PhotoExplorer(root)
    root.mainloop()


if __name__ == "__main__":
    main()