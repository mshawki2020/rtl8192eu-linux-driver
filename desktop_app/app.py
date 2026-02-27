from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from comparator import BarcodeComparator


class BarcodeReconcilerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Barcode Reconciler (Warehouse ↔ SAP)")
        self.root.geometry("760x470")

        self.comparator = BarcodeComparator()

        self.reference_path: Path | None = None
        self.sap_path: Path | None = None
        self.reference_df = None
        self.sap_df = None
        self.last_result = None

        self.reference_detected_col: str | None = None
        self.sap_detected_col: str | None = None

        self._build_ui()

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="AI Barcode Reconciliation", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        ttk.Label(
            frame,
            text="Upload reference warehouse file and SAP file, compare, then export existing/missing barcodes.",
        ).pack(anchor="w", pady=(4, 16))

        file_row = ttk.Frame(frame)
        file_row.pack(fill=tk.X, pady=6)

        ttk.Button(file_row, text="1) Upload Reference Excel", command=self.load_reference).pack(side=tk.LEFT)
        self.reference_label = ttk.Label(file_row, text="No file selected", width=70)
        self.reference_label.pack(side=tk.LEFT, padx=10)

        file_row2 = ttk.Frame(frame)
        file_row2.pack(fill=tk.X, pady=6)

        ttk.Button(file_row2, text="2) Upload SAP Excel", command=self.load_sap).pack(side=tk.LEFT)
        self.sap_label = ttk.Label(file_row2, text="No file selected", width=70)
        self.sap_label.pack(side=tk.LEFT, padx=10)

        detect_frame = ttk.LabelFrame(frame, text="Detected Barcode Columns", padding=10)
        detect_frame.pack(fill=tk.X, pady=(16, 8))

        ttk.Label(detect_frame, text="Reference:").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        self.reference_col_combo = ttk.Combobox(detect_frame, state="readonly", width=50)
        self.reference_col_combo.grid(row=0, column=1, sticky="w", pady=4)

        ttk.Label(detect_frame, text="SAP:").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        self.sap_col_combo = ttk.Combobox(detect_frame, state="readonly", width=50)
        self.sap_col_combo.grid(row=1, column=1, sticky="w", pady=4)

        action_row = ttk.Frame(frame)
        action_row.pack(fill=tk.X, pady=10)

        ttk.Button(action_row, text="Compare Files", command=self.compare_files).pack(side=tk.LEFT)
        ttk.Button(action_row, text="Export Result Excel", command=self.export_result).pack(side=tk.LEFT, padx=10)

        self.status = tk.StringVar(value="Ready")
        ttk.Label(frame, textvariable=self.status, foreground="navy").pack(anchor="w", pady=(8, 4))

        self.summary_text = tk.Text(frame, height=10)
        self.summary_text.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

    def load_reference(self) -> None:
        path = self._pick_excel_file()
        if not path:
            return
        try:
            df = self.comparator.load_excel(path)
            self.reference_df = df
            self.reference_path = Path(path)
            self.reference_label.configure(text=self.reference_path.name)
            self._update_combo(self.reference_col_combo, list(map(str, df.columns)))

            detection = self.comparator.detect_barcode_column(df, "reference")
            if detection.column:
                self.reference_col_combo.set(detection.column)
                self.reference_detected_col = detection.column
            self.status.set(f"Reference loaded ({detection.reason})")
        except Exception as exc:
            messagebox.showerror("Load error", f"Could not load reference file:\n{exc}")

    def load_sap(self) -> None:
        path = self._pick_excel_file()
        if not path:
            return
        try:
            df = self.comparator.load_excel(path)
            self.sap_df = df
            self.sap_path = Path(path)
            self.sap_label.configure(text=self.sap_path.name)
            self._update_combo(self.sap_col_combo, list(map(str, df.columns)))

            detection = self.comparator.detect_barcode_column(df, "sap")
            if detection.column:
                self.sap_col_combo.set(detection.column)
                self.sap_detected_col = detection.column
            self.status.set(f"SAP loaded ({detection.reason})")
        except Exception as exc:
            messagebox.showerror("Load error", f"Could not load SAP file:\n{exc}")

    def compare_files(self) -> None:
        if self.reference_df is None or self.sap_df is None:
            messagebox.showwarning("Missing files", "Please upload both files first.")
            return

        ref_col = self.reference_col_combo.get()
        sap_col = self.sap_col_combo.get()
        if not ref_col or not sap_col:
            messagebox.showwarning("Missing columns", "Please select barcode columns for both files.")
            return

        try:
            result = self.comparator.compare(self.reference_df, self.sap_df, ref_col, sap_col)
            self.last_result = result

            self.comparator.remember_selection("reference", ref_col, self.reference_df)
            self.comparator.remember_selection("sap", sap_col, self.sap_df)

            self.summary_text.delete("1.0", tk.END)
            self.summary_text.insert(
                tk.END,
                (
                    f"Comparison completed.\n\n"
                    f"Reference barcode column: {result.reference_barcode_column}\n"
                    f"SAP barcode column: {result.sap_barcode_column}\n\n"
                    f"Existing barcodes in SAP (found in reference): {len(result.existing_rows)}\n"
                    f"Missing barcodes in SAP (not found in reference): {len(result.missing_rows)}\n"
                ),
            )
            self.status.set("Comparison completed. Ready to export.")
        except Exception as exc:
            messagebox.showerror("Comparison error", f"Could not compare files:\n{exc}")

    def export_result(self) -> None:
        if self.last_result is None:
            messagebox.showwarning("No result", "Please run comparison first.")
            return

        path = filedialog.asksaveasfilename(
            title="Save comparison result",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile="barcode_comparison_result.xlsx",
        )
        if not path:
            return

        try:
            self.comparator.export_result(self.last_result, path)
            messagebox.showinfo("Export complete", f"Result exported successfully:\n{path}")
            self.status.set("Export completed.")
        except Exception as exc:
            messagebox.showerror("Export error", f"Could not export result:\n{exc}")

    @staticmethod
    def _update_combo(combo: ttk.Combobox, values: list[str]) -> None:
        combo["values"] = values
        if values:
            combo.set(values[0])

    @staticmethod
    def _pick_excel_file() -> str:
        return filedialog.askopenfilename(
            title="Select Excel file",
            filetypes=[("Excel files", "*.xlsx *.xls *.xlsm")],
        )


def main() -> None:
    root = tk.Tk()
    app = BarcodeReconcilerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
