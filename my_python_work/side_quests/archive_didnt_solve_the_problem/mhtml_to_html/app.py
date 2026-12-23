"""Run without arguments for a file-picker window, or pass a saved archive."""

import argparse
from pathlib import Path
from queue import Empty, Queue
import sys
from threading import Thread
import webbrowser

if __package__:
    from .converter import convert_mhtml_to_html
else:
    from converter import convert_mhtml_to_html


def warning_summary(result):
    return (
        "HTML was saved successfully.\n\n"
        f"{len(result.warnings)} referenced files were not included in the saved MHTML. "
        "Some fonts, icons or images may look different.\n\n"
        "Nothing was downloaded from the internet.\n\n"
        f"Full list: {result.assets / 'missing-resources.txt'}"
    )


def launch():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    root = tk.Tk()
    root.title("MHTML to HTML")
    root.geometry("620x290")
    root.minsize(440, 290)
    source, output = tk.StringVar(), tk.StringVar()
    status = tk.StringVar(value="Ready")
    events = Queue()
    result = None
    busy = False
    frame = ttk.Frame(root, padding=18)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(0, weight=1)

    def browse_source():
        selected = filedialog.askopenfilename(filetypes=[("Saved webpages", "*.mhtml *.mht")])
        if selected:
            source.set(selected)
            output.set(str(Path(selected).with_suffix(".html")))

    def browse_output():
        selected = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("HTML", "*.html")])
        if selected:
            output.set(selected)

    controls = []
    for row, label, variable, command in (
        (0, "MHTML file", source, browse_source), (2, "Output HTML", output, browse_output)
    ):
        ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w")
        entry = ttk.Entry(frame, textvariable=variable)
        entry.grid(row=row + 1, column=0, sticky="ew", pady=(6, 14))
        button = ttk.Button(frame, text="Browse...", command=command)
        button.grid(row=row + 1, column=1, padx=(8, 0), pady=(6, 14))
        controls.extend((entry, button))

    def worker(source_path, target_path):
        try:
            events.put((True, convert_mhtml_to_html(source_path, target_path)))
        except Exception as error:
            events.put((False, str(error)))

    def start():
        nonlocal busy, result
        if busy:
            return
        if not source.get().strip() or not output.get().strip():
            messagebox.showerror("Choose files", "Choose an MHTML file and an output HTML path.")
            return
        busy, result = True, None
        for control in controls:
            control.state(["disabled"])
        open_button.state(["disabled"])
        progress.start()
        status.set("Extracting saved page...")
        Thread(target=worker, args=(source.get(), output.get()), daemon=True).start()

    convert_button = ttk.Button(frame, text="Convert", command=start)
    convert_button.grid(row=4, column=0, sticky="ew")
    controls.append(convert_button)
    open_button = ttk.Button(frame, text="Open HTML", command=lambda: webbrowser.open(result.path.as_uri()))
    open_button.grid(row=4, column=1, padx=(8, 0))
    open_button.state(["disabled"])
    progress = ttk.Progressbar(frame, mode="indeterminate")
    progress.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(14, 6))
    ttk.Label(frame, textvariable=status).grid(row=6, column=0, columnspan=2, sticky="w")

    def poll():
        nonlocal busy, result
        try:
            success, value = events.get_nowait()
        except Empty:
            pass
        else:
            busy = False
            progress.stop()
            for control in controls:
                control.state(["!disabled"])
            if success:
                result = value
                open_button.state(["!disabled"])
                status.set(f"Saved HTML + {result.resource_count} resources. Missing files: {len(result.warnings)}")
                if result.warnings:
                    messagebox.showwarning("Saved with missing resources", warning_summary(result))
            else:
                status.set("Conversion failed.")
                messagebox.showerror("Conversion failed", value)
        root.after(100, poll)

    def close():
        if busy:
            messagebox.showinfo("Conversion running", "Let conversion finish before closing the window.")
        else:
            root.destroy()

    root.protocol("WM_DELETE_WINDOW", close)
    root.after(100, poll)
    root.mainloop()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        launch()
        return 0
    parser = argparse.ArgumentParser(description="Extract a saved MHTML page to HTML and local assets.")
    parser.add_argument("source", help="Local .mhtml or .mht file")
    parser.add_argument("-o", "--output", help="Output HTML path; defaults to the source name with .html")
    args = parser.parse_args(argv)
    try:
        result = convert_mhtml_to_html(args.source, args.output)
    except (ValueError, OSError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Created: {result.path}\nAssets: {result.assets}\nResources: {result.resource_count}")
    for warning in result.warnings:
        print(f"Warning: {warning}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
