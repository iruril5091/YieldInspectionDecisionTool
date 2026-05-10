import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import pandas as pd
import numpy as np
from datetime import datetime


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("MUV")

        self.df = None
        self.sheetID = None

        # 按鈕：載入CSV
        self.btn_load = tk.Button(root, text="載入CSV", command=self.load_analysis_data)
        self.btn_load.pack(pady=5)

        # Treeview 顯示資料
        self.tree = ttk.Treeview(root, height=15, show="headings")
        self.tree.pack(pady=5, fill=tk.BOTH, expand=True)

        self.tree.bind("<Button-1>", self.on_single_click)

        # 儲存按鈕
        self.btn_save = tk.Button(root, text="儲存結果", command=self.save_result)
        self.btn_save.pack(pady=5)
        self.btn_save.config(state="disabled")

        # 暫存
        self.combobox = None
        self.selected_rowid = None

        self.root.bind("<FocusIn>", self.on_focus_in)

    # ---------------- CSV 載入 ----------------
    def load_analysis_data(self):
        filename = filedialog.askopenfilename(
            title="選擇資料檔案",
            filetypes=[("CSV Files", "*.csv")]
        )
        if not filename:
            return

        df = pd.read_csv(filename, header=None)
        df_cleaned = df.dropna(axis=1, how="all")

        columns = ["Date", "EQP", "ID", "Wafer_id", "Color", "Wafer_area", "Chip"]
        df_cleaned.columns = columns

        chip_sort_list = [23, 13, 32, 22, 12, 21, 11]
        df_cleaned["Chip"] = pd.Categorical(
            df_cleaned["Chip"],
            categories=chip_sort_list,
            ordered=True
        )

        sorted_df = df_cleaned.sort_values(by="Chip")
        df_reset = sorted_df.reset_index(drop=True)

        self.sheetID = df_reset["ID"].unique()[0]

        df_reset["ID"] = (
            df_reset["ID"].astype(str)
            + "_"
            + df_reset["Chip"].astype(str)
            + "_0"
        )

        # 建立空 DataFrame
        columns = ["#ID", "From", "To", "Yield", "Type", "NG", "Null", "OK"]
        self.df = pd.DataFrame({col: [np.nan] for col in columns}, index=range(len(df_reset)))
        self.df.fillna("0", inplace=True)

        self.df["#ID"] = df_reset["ID"]
        self.df["From"] = df_reset["Wafer_id"]
        self.df["To"] = np.nan

        self.display_data()
        self.btn_save.config(state="normal")

    # ---------------- 顯示資料 ----------------
    def display_data(self):
        self.tree.delete(*self.tree.get_children())

        if self.df is None:
            return

        self.tree["columns"] = list(self.df.columns)

        for col in self.df.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=160, anchor="center")

        for idx, row in self.df.iterrows():
            self.tree.insert("", "end", iid=idx, values=list(row))

        self.selected_rowid = None

    # ---------------- 點擊 Type 欄位 ----------------
    def on_single_click(self, event):
        rowid = self.tree.identify_row(event.y)
        colid = self.tree.identify_column(event.x)

        if not rowid or not colid:
            return

        col_index = int(colid.replace("#", "")) - 1

        if self.tree["columns"][col_index] != "Type":
            return

        x, y, width, height = self.tree.bbox(rowid, colid)

        self.radio_window = tk.Toplevel(self.root)
        self.radio_window.title("選擇Type")
        self.radio_window.geometry(
            f"200x150+{self.root.winfo_x() + x}+{self.root.winfo_y() + y}"
        )

        self.radio_var = tk.StringVar(value="Pass")

        current_value = self.tree.set(rowid, "Type")
        if current_value in ["Pass", "Fail"]:
            self.radio_var.set(current_value.strip())

        tk.Radiobutton(
            self.radio_window, text="Pass",
            variable=self.radio_var, value="Pass"
        ).pack(anchor="w", pady=5)

        tk.Radiobutton(
            self.radio_window, text="Fail",
            variable=self.radio_var, value="Fail"
        ).pack(anchor="w", pady=5)

        tk.Button(
            self.radio_window,
            text="確定",
            command=lambda: self.on_apply(rowid)
        ).pack(pady=10)

    # ---------------- 套用選擇 ----------------
    def on_apply(self, rowid):
        if not hasattr(self, "radio_window") or self.radio_window is None:
            return

        selected_value = self.radio_var.get()

        self.tree.set(rowid, "Type", selected_value)

        index = int(rowid)
        self.df.at[index, "Type"] = selected_value

        self.radio_window.destroy()
        self.radio_window = None

    # ---------------- 儲存 ----------------
    def save_result(self):
        time = datetime.now()
        formatted_date = time.strftime("%Y%m%d%H%M%S")

        default_filename = f"UAMUV100_{self.sheetID}_{formatted_date}_UV_INSP.csv"

        save_path = filedialog.asksaveasfilename(
            title="儲存資料",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile=default_filename
        )

        if save_path:
            self.df.to_csv(save_path, index=False)
            messagebox.showinfo("完成", "資料已儲存！")

    # ---------------- focus ----------------
    def on_focus_in(self, event):
        if self.combobox is not None:
            self.on_apply(None)


# ---------------- 主程式 ----------------
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("1280x600")
    app = App(root)
    root.mainloop()