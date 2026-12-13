import tkinter as tk
from tkinter import ttk, messagebox
import datetime
from memlogic import MemoryManager

# --- Colors & Styles ---
COLOR_BG = "#0f172a"
COLOR_CARD = "#1e293b"
COLOR_PRIMARY = "#4ade80"
COLOR_PRIMARY_HOVER = "#22c55e"
COLOR_SECONDARY = "#8b5cf6"
COLOR_FREE = "#10b981"
COLOR_ALLOCATED = "#f43f5e"
COLOR_TEXT = "#f8fafc"
COLOR_TEXT_MUTED = "#94a3b8"
COLOR_BORDER = "#334155"

# --- Main App Class ---
class MemorySimulatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Memory Management Simulator")
        self.root.geometry("1100x850")
        self.root.configure(bg=COLOR_BG)
        
        self.manager = None
        self.process_queue = []
        self.current_proc_idx = 0
        self.proc_counter = 1
        
        self._setup_ui()
        self.log("Waiting for initialization...", "info")

    def _setup_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg=COLOR_BG, pady=20)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="Memory Management Simulator", font=("Outfit", 28, "bold"), 
                 fg=COLOR_PRIMARY, bg=COLOR_BG).pack()
        tk.Label(header_frame, text="Interactive Visualization of First Fit, Best Fit, and Worst Fit Allocation", 
                 font=("Outfit", 12), fg=COLOR_TEXT_MUTED, bg=COLOR_BG).pack()

        # Main Container (Scrollable)
        main_canvas = tk.Canvas(self.root, bg=COLOR_BG, highlightthickness=0)
        main_canvas.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        scrollbar.pack(side="right", fill="y")
        
        main_canvas.configure(yscrollcommand=scrollbar.set)
        main_canvas.bind("<Configure>", lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all")))
        
        self.container = tk.Frame(main_canvas, bg=COLOR_BG, padx=40)
        main_canvas.create_window((0, 0), window=self.container, anchor="nw", width=1050)

        # 1. Controls Section
        self._create_controls_panel()
        
        # 2. Stats Section
        self._create_stats_panel()
        
        # 3. Visualization Section (Bar)
        self._create_viz_panel()
        
        # 4. Grid Section
        self._create_grid_panel()
        
        # 5. Table & Log Section
        self._create_table_log_panel()

    def _create_controls_panel(self):
        panel = tk.Frame(self.container, bg=COLOR_CARD, padx=25, pady=25, 
                         highlightbackground=COLOR_BORDER, highlightthickness=1)
        panel.pack(fill="x", pady=(0, 20))
        
        grid = tk.Frame(panel, bg=COLOR_CARD)
        grid.pack(fill="x")
        grid.columnconfigure((0, 1, 2), weight=1)

        # Total Memory
        f1 = tk.Frame(grid, bg=COLOR_CARD)
        f1.grid(row=0, column=0, sticky="ew", padx=10)
        tk.Label(f1, text="TOTAL MEMORY SIZE", font=("Outfit", 9, "bold"), 
                 fg=COLOR_TEXT_MUTED, bg=COLOR_CARD).pack(anchor="w", pady=(0, 5))
        self.ent_total_mem = tk.Entry(f1, bg=COLOR_BG, fg=COLOR_TEXT, insertbackground=COLOR_TEXT,
                                     font=("Outfit", 12), relief="flat", highlightthickness=1,
                                     highlightbackground=COLOR_BORDER)
        self.ent_total_mem.insert(0, "1000")
        self.ent_total_mem.pack(fill="x", ipady=8)

        # Algorithm
        f2 = tk.Frame(grid, bg=COLOR_CARD)
        f2.grid(row=0, column=1, sticky="ew", padx=10)
        tk.Label(f2, text="ALLOCATION ALGORITHM", font=("Outfit", 9, "bold"), 
                 fg=COLOR_TEXT_MUTED, bg=COLOR_CARD).pack(anchor="w", pady=(0, 5))
        self.cbo_algo = ttk.Combobox(f2, values=["First Fit", "Best Fit", "Worst Fit"], state="readonly")
        self.cbo_algo.current(0)
        self.cbo_algo.pack(fill="x", ipady=8)

        # Process Sizes
        f3 = tk.Frame(grid, bg=COLOR_CARD)
        f3.grid(row=0, column=2, sticky="ew", padx=10)
        tk.Label(f3, text="PROCESS SIZES (COMMA SEPERATED)", font=("Outfit", 9, "bold"), 
                 fg=COLOR_TEXT_MUTED, bg=COLOR_CARD).pack(anchor="w", pady=(0, 5))
        self.ent_procs = tk.Entry(f3, bg=COLOR_BG, fg=COLOR_TEXT, insertbackground=COLOR_TEXT,
                                  font=("Outfit", 12), relief="flat", highlightthickness=1,
                                  highlightbackground=COLOR_BORDER)
        self.ent_procs.insert(0, "212, 417, 112, 426")
        self.ent_procs.pack(fill="x", ipady=8)

        # Buttons
        btn_row = tk.Frame(panel, bg=COLOR_CARD, pady=20)
        btn_row.pack(fill="x")
        
        self.btn_init = self._create_btn(btn_row, "Initialize Memory", self.initialize, COLOR_PRIMARY)
        self.btn_init.pack(side="left", padx=5, expand=True, fill="x")
        
        self.btn_step = self._create_btn(btn_row, "Step-by-Step", self.step_allocation, COLOR_PRIMARY)
        self.btn_step.pack(side="left", padx=5, expand=True, fill="x")
        self.btn_step.config(state="disabled")

        self.btn_all = self._create_btn(btn_row, "Allocate All", self.allocate_all, COLOR_PRIMARY)
        self.btn_all.pack(side="left", padx=5, expand=True, fill="x")
        self.btn_all.config(state="disabled")

        self.btn_reset = self._create_btn(btn_row, "Reset System", self.reset_simulator, COLOR_SECONDARY)
        self.btn_reset.pack(side="left", padx=5, expand=True, fill="x")

    def _create_stats_panel(self):
        panel = tk.Frame(self.container, bg=COLOR_BG)
        panel.pack(fill="x", pady=(0, 20))

        occupancy = tk.Frame(panel, bg=COLOR_CARD, padx=20, pady=16,
                             highlightbackground=COLOR_BORDER, highlightthickness=1)
        occupancy.pack(fill="x", padx=10)
        tk.Label(occupancy, text="MEMORY OCCUPANCY", font=("Outfit", 9, "bold"),
                 fg=COLOR_TEXT_MUTED, bg=COLOR_CARD).pack(anchor="w", pady=(0, 10))
        self.occupancy_canvas = tk.Canvas(occupancy, height=32, bg=COLOR_BG, highlightthickness=0)
        self.occupancy_canvas.pack(fill="x")
        self.occupancy_info = tk.Label(occupancy, text="Initialize memory to view usage",
                                       font=("Outfit", 10), fg=COLOR_TEXT, bg=COLOR_CARD)
        self.occupancy_info.pack(anchor="w", pady=(8, 0))
        self.occupancy_canvas.bind("<Configure>", lambda _event: self._render_occupancy())

    def _create_viz_panel(self):
        self.viz_container = tk.Frame(self.container, bg=COLOR_CARD, padx=25, pady=25, 
                                     highlightbackground=COLOR_BORDER, highlightthickness=1)
        # Hidden initially
        
        tk.Label(self.viz_container, text="Memory Map", font=("Outfit", 14, "bold"), 
                 fg=COLOR_TEXT, bg=COLOR_CARD).pack(anchor="w", pady=(0, 15))
        
        self.canvas_viz = tk.Canvas(self.viz_container, height=100, bg="#064e3b", highlightthickness=0)
        self.canvas_viz.pack(fill="x")
        
        self.marker_viz = tk.Canvas(self.viz_container, height=30, bg=COLOR_CARD, highlightthickness=0)
        self.marker_viz.pack(fill="x", pady=(5, 0))

    def _create_grid_panel(self):
        self.grid_container = tk.Frame(self.container, bg=COLOR_CARD, padx=25, pady=25, 
                                      highlightbackground=COLOR_BORDER, highlightthickness=1)
        # Hidden initially
        
        tk.Label(self.grid_container, text="Physical Memory Grid Map", font=("Outfit", 14, "bold"), 
                 fg=COLOR_TEXT, bg=COLOR_CARD).pack(anchor="w", pady=(0, 10))
        
        self.grid_info = tk.Label(self.grid_container, text="1 Cell = 10 Units", font=("Outfit", 9), 
                                 fg=COLOR_TEXT_MUTED, bg=COLOR_CARD)
        self.grid_info.pack(anchor="w", pady=(0, 15))

        self.canvas_grid = tk.Canvas(self.grid_container, height=150, bg=COLOR_BG, highlightthickness=0)
        self.canvas_grid.pack(fill="x")

    def _create_table_log_panel(self):
        row = tk.Frame(self.container, bg=COLOR_BG)
        row.pack(fill="x", pady=(0, 20))
        row.columnconfigure((0, 1), weight=1)

        # Table
        self.table_frame = tk.Frame(row, bg=COLOR_CARD, padx=20, pady=20, 
                                   highlightbackground=COLOR_BORDER, highlightthickness=1)
        self.table_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(self.table_frame, text="ALLOCATION TABLE", font=("Outfit", 10, "bold"), 
                 fg=COLOR_TEXT_MUTED, bg=COLOR_CARD).pack(anchor="w", pady=(0, 10))
        
        style = ttk.Style()
        style.configure("Treeview", background=COLOR_CARD, foreground=COLOR_TEXT, 
                        fieldbackground=COLOR_CARD, borderwidth=0)
        style.map("Treeview", background=[('selected', COLOR_PRIMARY)])
        
        self.tree = ttk.Treeview(self.table_frame, columns=("Base", "Limit", "Size", "Status"), show="headings", height=8)
        self.tree.heading("Base", text="BASE")
        self.tree.heading("Limit", text="LIMIT")
        self.tree.heading("Size", text="SIZE")
        self.tree.heading("Status", text="STATUS")
        self.tree.column("Base", width=80)
        self.tree.column("Limit", width=80)
        self.tree.column("Size", width=80)
        self.tree.column("Status", width=120)
        self.tree.pack(fill="both", expand=True)

        # Log
        log_frame = tk.Frame(row, bg=COLOR_CARD, padx=20, pady=20, 
                             highlightbackground=COLOR_BORDER, highlightthickness=1)
        log_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        tk.Label(log_frame, text="SYSTEM LOGS", font=("Outfit", 10, "bold"), 
                 fg=COLOR_TEXT_MUTED, bg=COLOR_CARD).pack(anchor="w", pady=(0, 10))
        
        self.log_text = tk.Text(log_frame, bg=COLOR_BG, fg=COLOR_TEXT_MUTED, font=("Fira Code", 9),
                                relief="flat", height=10, state="disabled")
        self.log_text.pack(fill="both", expand=True)
        
        # Tags for log colors
        self.log_text.tag_config("info", foreground="#38bdf8")
        self.log_text.tag_config("success", foreground="#10b981")
        self.log_text.tag_config("error", foreground="#f43f5e")
        self.log_text.tag_config("warn", foreground="#fbbf24")

    def _create_btn(self, parent, text, cmd, color):
        btn = tk.Button(parent, text=text, command=cmd, font=("Outfit", 10, "bold"), 
                        fg="white", bg=color, activebackground=COLOR_PRIMARY_HOVER,
                        activeforeground="white", relief="flat", cursor="hand2", padx=15, pady=8)
        return btn

    # --- Actions ---
    def log(self, msg, level="info"):
        self.log_text.config(state="normal")
        time_str = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{time_str}] ", "muted")
        self.log_text.insert("end", f"{msg}\n", level)
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def initialize(self):
        try:
            total_size = int(self.ent_total_mem.get())
            if total_size <= 0: raise ValueError
        except:
            messagebox.showerror("Error", "Invalid Total Memory Size")
            return

        proc_str = self.ent_procs.get()
        try:
            self.process_queue = [int(s.strip()) for s in proc_str.split(",") if s.strip()]
            if not self.process_queue: raise ValueError
        except:
            messagebox.showerror("Error", "Invalid Process Sizes")
            return

        self.manager = MemoryManager(total_size)
        self.current_proc_idx = 0
        self.proc_counter = 1
        
        algo = self.cbo_algo.get()
        
        # Show panels
        self.viz_container.pack(fill="x", pady=(0, 20))
        self.grid_container.pack(fill="x", pady=(0, 20))
        
        # UI State
        self.btn_step.config(state="normal")
        self.btn_all.config(state="normal")
        self.btn_init.config(state="disabled")
        self.ent_total_mem.config(state="disabled")
        self.cbo_algo.config(state="disabled")
        self.ent_procs.config(state="disabled")
        
        self.log(f"System Initialized using {algo}.", "info")
        self.log(f"Total Memory: {total_size} units.", "info")
        self.log(f"Loaded {len(self.process_queue)} processes.", "info")
        
        self.render()

    def step_allocation(self):
        if not self.manager or self.current_proc_idx >= len(self.process_queue):
            self.log("No more processes in queue.", "info")
            self.btn_step.config(state="disabled")
            self.btn_all.config(state="disabled")
            return

        size = self.process_queue[self.current_proc_idx]
        p_id = f"P{self.proc_counter}"
        algo = self.cbo_algo.get()
        
        success = False
        if algo == "First Fit":
            success = self.manager.allocate_first_fit(p_id, size)
        elif algo == "Best Fit":
            success = self.manager.allocate_best_fit(p_id, size)
        else:
            success = self.manager.allocate_worst_fit(p_id, size)
            
        if success:
            self.log(f"{p_id} allocated {size} units successfully.", "success")
        else:
            self.log(f"Allocation failed for {p_id} ({size} units). No contiguous block.", "error")
        
        self.current_proc_idx += 1
        self.proc_counter += 1
        self.render()
        
        if self.current_proc_idx >= len(self.process_queue):
            self.log("All processes processed.", "info")
            self.btn_step.config(state="disabled")
            self.btn_all.config(state="disabled")

    def allocate_all(self):
        while self.current_proc_idx < len(self.process_queue):
            self.step_allocation()

    def reset_simulator(self):
        self.manager = None
        self.process_queue = []
        self.current_proc_idx = 0
        self.proc_counter = 1
        
        self.viz_container.pack_forget()
        self.grid_container.pack_forget()
        
        self.btn_init.config(state="normal")
        self.btn_step.config(state="disabled")
        self.btn_all.config(state="disabled")
        self.ent_total_mem.config(state="normal")
        self.cbo_algo.config(state="normal")
        self.ent_procs.config(state="normal")
        
        self._render_occupancy()
        self.log("System reset.", "info")
        self._clear_tree()

    def _clear_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def render(self):
        if not self.manager: return
        layout = self.manager.get_memory_layout()
        total = self.manager.total_size
        self._render_occupancy()
        
        # 1. Bar Visualization
        self.canvas_viz.delete("all")
        self.marker_viz.delete("all")
        
        canvas_width = self.canvas_viz.winfo_width()
        if canvas_width <= 1: canvas_width = 950 # Fallback
        
        # Draw blocks
        for block in layout:
            x1 = (block["base"] / total) * canvas_width
            x2 = (block["limit"] / total) * canvas_width
            color = COLOR_FREE if block["is_free"] else COLOR_ALLOCATED
            
            # Simple bar
            self.canvas_viz.create_rectangle(x1, 0, x2, 100, fill=color, outline="#000000", width=1)
            
            # Text label
            if (x2 - x1) > 40:
                lbl = "Free" if block["is_free"] else block["proc_id"]
                self.canvas_viz.create_text((x1 + x2)/2, 40, text=lbl, fill="white", font=("Outfit", 12, "bold"))
                self.canvas_viz.create_text((x1 + x2)/2, 65, text=str(block["size"]), fill="white", font=("Outfit", 9))

            # Markers
            self.marker_viz.create_text(x1, 15, text=str(block["base"]), fill=COLOR_TEXT_MUTED, font=("Fira Code", 8))
            if block == layout[-1]:
                self.marker_viz.create_text(x2, 15, text=str(block["limit"]), fill=COLOR_TEXT_MUTED, font=("Fira Code", 8))

        # 2. Table
        self._clear_tree()
        for block in layout:
            status = "Free" if block["is_free"] else block["proc_id"]
            self.tree.insert("", "end", values=(block["base"], block["limit"], f"{block['size']} units", status))

        # 3. Grid Visualization
        self.canvas_grid.delete("all")
        units_per_cell = max(10, total // 200)
        self.grid_info.config(text=f"Total Cells: {total // units_per_cell} | (1 Cell = {units_per_cell} Units)")
        
        cells_x = 40
        cell_size = 18
        spacing = 4
        
        for i in range(total // units_per_cell):
            row = i // cells_x
            col = i % cells_x
            
            cell_start = i * units_per_cell
            cell_end = cell_start + units_per_cell
            
            is_allocated = False
            for block in layout:
                if not block["is_free"] and (cell_start < block["limit"] and cell_end > block["base"]):
                    is_allocated = True
                    break
            
            color = COLOR_ALLOCATED if is_allocated else "#1e293b"
            outline = "#4ade80" if not is_allocated else "#f43f5e"
            
            x1 = col * (cell_size + spacing)
            y1 = row * (cell_size + spacing)
            self.canvas_grid.create_rectangle(x1, y1, x1+cell_size, y1+cell_size, fill=color, outline=outline, width=1)
        
        self.canvas_grid.config(height=( (total//units_per_cell)//cells_x + 1) * (cell_size+spacing) + 20)

    def _render_occupancy(self):
        self.occupancy_canvas.delete("all")
        if not self.manager:
            self.occupancy_info.config(text="Initialize memory to view usage")
            return

        width = self.occupancy_canvas.winfo_width()
        if width <= 1:
            return

        total = self.manager.total_size
        layout = self.manager.get_memory_layout()
        allocated = sum(block["size"] for block in layout if not block["is_free"])
        free = total - allocated
        filled_width = width * allocated / total

        self.occupancy_canvas.create_rectangle(0, 0, width, 32, fill=COLOR_FREE, outline="")
        if allocated:
            self.occupancy_canvas.create_rectangle(0, 0, filled_width, 32,
                                                   fill=COLOR_ALLOCATED, outline="")
        self.occupancy_canvas.create_text(width / 2, 16, text=f"{allocated / total:.1%} allocated",
                                          fill=COLOR_TEXT, font=("Outfit", 10, "bold"))
        self.occupancy_info.config(
            text=f"{allocated:,} units allocated    |    {free:,} units free    |    {total:,} total"
        )

if __name__ == "__main__":
    root = tk.Tk()
    # Attempt to use modern theme if available
    style = ttk.Style()
    if "clam" in style.theme_names():
        style.theme_use("clam")
        
    app = MemorySimulatorApp(root)
    root.mainloop()
