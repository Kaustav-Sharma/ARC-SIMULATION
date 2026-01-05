import customtkinter as ctk
from tkinter import messagebox
import random


class ARCCache:
    """
    This class implements the logic for the Adaptive Replacement Cache (ARC).
    It manages the four lists (T1, T2, B1, B2) and the adaptive parameter 'p'.
    """
    def __init__(self, c):
        self.c = c
        self.p = 0
        self.T1, self.T2, self.B1, self.B2 = [], [], [], []
        self.hits, self.misses = 0, 0

    def request(self, page):
        if page in self.T1:
            self.hits += 1
            self.T1.remove(page)
            self.T2.append(page)
            return "HIT (in T1 -> promoted to T2)"
        
        if page in self.T2:
            self.hits += 1
            self.T2.remove(page)
            self.T2.append(page)
            return "HIT (in T2)"

        self.misses += 1
        
        if page in self.B1:
            delta = 1 if len(self.B1) >= len(self.B2) else len(self.B2) / len(self.B1)
            self.p = min(self.c, self.p + delta)
            self._replace(page)
            self.B1.remove(page)
            self.T2.append(page)
            return f"MISS (in B1 -> adapt p to {self.p:.2f})"

        if page in self.B2:
            delta = 1 if len(self.B2) >= len(self.B1) else len(self.B1) / len(self.B2)
            self.p = max(0, self.p - delta)
            self._replace(page)
            self.B2.remove(page)
            self.T2.append(page)
            return f"MISS (in B2 -> adapt p to {self.p:.2f})"

        if len(self.T1) + len(self.T2) == self.c:
            self._replace(page)
        
        self.T1.append(page)
        return "MISS (new page)"

    def _replace(self, page):
        if len(self.T1) > 0 and (len(self.T1) > self.p or (page in self.B2 and len(self.T1) == self.p)):
            evicted = self.T1.pop(0)
            self.B1.append(evicted)
            if len(self.B1) > self.c:
                self.B1.pop(0)
        else:
            if len(self.T2) > 0:
                evicted = self.T2.pop(0)
                self.B2.append(evicted)
                if len(self.B2) > self.c:
                    self.B2.pop(0)


class ArcGui(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Modern ARC Simulator")
        self.geometry("900x750")
        
        ctk.set_appearance_mode("System") # Modes: "System" (default), "Dark", "Light"
        ctk.set_default_color_theme("blue") # Themes: "blue" (default), "green", "dark-blue"
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Input & Generation Frame ---
        self.main_input_frame = ctk.CTkFrame(self)
        self.main_input_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.main_input_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self.main_input_frame, text="Cache Size (c):").grid(row=0, column=0, padx=10, pady=5)
        self.cache_size_entry = ctk.CTkEntry(self.main_input_frame, width=120)
        self.cache_size_entry.grid(row=0, column=1, sticky="w")
        self.cache_size_entry.insert(0, "10")

        # Trace Generator
        self.create_trace_generator()

        ctk.CTkLabel(self.main_input_frame, text="Memory Trace:").grid(row=2, column=0, padx=10, pady=5)
        self.trace_entry = ctk.CTkEntry(self.main_input_frame)
        self.trace_entry.grid(row=2, column=1, sticky="we", padx=(0, 10))
        self.trace_entry.insert(0, "1,2,3,4,1,2,5,6,1,2,3,7,8,9")

        run_button = ctk.CTkButton(self.main_input_frame, text="Run Simulation", command=self.run_simulation)
        run_button.grid(row=3, column=1, pady=10, sticky="w")
        
        clear_button = ctk.CTkButton(self.main_input_frame, text="Clear", command=self.clear_all, fg_color="gray")
        clear_button.grid(row=3, column=1, pady=10, padx=(150, 0), sticky="w")

        # --- Results Frame ---
        self.results_frame = ctk.CTkFrame(self)
        self.results_frame.grid(row=1, column=0, rowspan=2, padx=10, pady=10, sticky="nsew")
        self.results_frame.grid_columnconfigure(0, weight=1)
        self.results_frame.grid_rowconfigure(5, weight=1)

        self.create_results_display()

    def create_trace_generator(self):
        gen_frame = ctk.CTkFrame(self.main_input_frame, fg_color="transparent")
        gen_frame.grid(row=1, column=0, columnspan=2, pady=5, sticky="ew")
        gen_frame.grid_columnconfigure(5, weight=1)

        ctk.CTkLabel(gen_frame, text="Generate Trace:").grid(row=0, column=0, padx=10)
        self.trace_type = ctk.CTkOptionMenu(gen_frame, values=["Looping", "Sequential Scan", "Random"])
        self.trace_type.grid(row=0, column=1, padx=5)

        ctk.CTkLabel(gen_frame, text="Length:").grid(row=0, column=2, padx=(10, 0))
        self.trace_len = ctk.CTkEntry(gen_frame, width=60)
        self.trace_len.grid(row=0, column=3, padx=5)
        self.trace_len.insert(0, "50")

        ctk.CTkLabel(gen_frame, text="Unique Pages:").grid(row=0, column=4, padx=(10, 0))
        self.trace_pages = ctk.CTkEntry(gen_frame, width=60)
        self.trace_pages.grid(row=0, column=5, padx=5)
        self.trace_pages.insert(0, "15")

        gen_button = ctk.CTkButton(gen_frame, text="Generate", width=80, command=self.generate_trace)
        gen_button.grid(row=0, column=6, padx=10)

    def create_results_display(self):
        # Stats Frame - Uses GRID for proper alignment
        stats_frame = ctk.CTkFrame(self.results_frame)
        stats_frame.grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.hits_label = ctk.CTkLabel(stats_frame, text="Hits: 0")
        self.hits_label.grid(row=0, column=0, padx=10, pady=5)
        
        self.misses_label = ctk.CTkLabel(stats_frame, text="Misses: 0")
        self.misses_label.grid(row=0, column=1, padx=10, pady=5)
        
        self.hit_rate_label = ctk.CTkLabel(stats_frame, text="Hit Rate: 0.00%")
        self.hit_rate_label.grid(row=0, column=2, padx=10, pady=5)
        
        self.p_label = ctk.CTkLabel(stats_frame, text="Parameter p: 0.0")
        self.p_label.grid(row=0, column=3, padx=10, pady=5)

        # List displays
        self.t1_label = self.create_list_display(self.results_frame, "T1 (MRU Cache)", 1)
        self.t2_label = self.create_list_display(self.results_frame, "T2 (MFU Cache)", 2)
        self.b1_label = self.create_list_display(self.results_frame, "B1 (MRU Ghost)", 3)
        self.b2_label = self.create_list_display(self.results_frame, "B2 (MFU Ghost)", 4)
        
        # Log
        self.log_box = ctk.CTkTextbox(self.results_frame, state="disabled")
        self.log_box.grid(row=5, column=0, padx=10, pady=10, sticky="nsew")

    def create_list_display(self, parent, title, row):
        # Create a frame to hold the title and content separately
        list_frame = ctk.CTkFrame(parent, fg_color="transparent")
        list_frame.grid(row=row, column=0, padx=10, pady=(5,0), sticky="ew")
        list_frame.grid_columnconfigure(0, weight=1)

        # Title Label
        title_label = ctk.CTkLabel(list_frame, text=title, font=ctk.CTkFont(weight="bold"))
        title_label.grid(row=0, column=0, sticky="w")

        # Content Label
        content_label = ctk.CTkLabel(list_frame, text="[]", wraplength=850, justify="left", anchor="w")
        content_label.grid(row=1, column=0, sticky="w")
        
        return content_label # Return the content label so we can update it
        
    def generate_trace(self):
        try:
            length = int(self.trace_len.get())
            num_pages = int(self.trace_pages.get())
            trace_type = self.trace_type.get()
            
            trace = []
            if trace_type == "Sequential Scan":
                trace = list(range(1, length + 1))
            elif trace_type == "Random":
                trace = [random.randint(1, num_pages) for _ in range(length)]
            elif trace_type == "Looping":
                hot_pages_count = max(1, num_pages // 5)
                hot_pages = random.sample(range(1, num_pages + 1), hot_pages_count)
                cold_pages = [p for p in range(1, num_pages + 1) if p not in hot_pages]
                
                for _ in range(length):
                    if random.random() < 0.8 and hot_pages:
                        trace.append(random.choice(hot_pages))
                    elif cold_pages:
                        trace.append(random.choice(cold_pages))
                    else:
                        trace.append(random.choice(hot_pages))

            self.trace_entry.delete(0, 'end')
            self.trace_entry.insert(0, ", ".join(map(str, trace)))
        
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid integers for trace generation.")
        
    def run_simulation(self):
        try:
            cache_size = int(self.cache_size_entry.get())
            trace_str = self.trace_entry.get()
            if not trace_str: return
            trace = [int(x.strip()) for x in trace_str.split(',')]
        except ValueError:
            messagebox.showerror("Input Error", "Cache size and trace must be valid integers.")
            return

        cache = ARCCache(cache_size)
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", ctk.END)
        
        for i, page in enumerate(trace):
            result = cache.request(page)
            self.log_box.insert(ctk.END, f"Step {i+1} | Request '{page}': {result}\n")
            self.update_display(cache)
        
        self.log_box.configure(state="disabled")
        self.log_box.see(ctk.END)

    def update_display(self, cache):
        self.hits_label.configure(text=f"Hits: {cache.hits}")
        self.misses_label.configure(text=f"Misses: {cache.misses}")
        total_reqs = cache.hits + cache.misses
        hit_rate = (cache.hits / total_reqs) * 100 if total_reqs > 0 else 0
        self.hit_rate_label.configure(text=f"Hit Rate: {hit_rate:.2f}%")
        self.p_label.configure(text=f"Parameter p: {cache.p:.2f}")

        self.t1_label.configure(text=str(cache.T1))
        self.t2_label.configure(text=str(cache.T2))
        self.b1_label.configure(text=str(cache.B1))
        self.b2_label.configure(text=str(cache.B2))

    def clear_all(self):
        self.hits_label.configure(text="Hits: 0")
        self.misses_label.configure(text="Misses: 0")
        self.hit_rate_label.configure(text="Hit Rate: 0.00%")
        self.p_label.configure(text="Parameter p: 0.0")
        self.t1_label.configure(text="[]")
        self.t2_label.configure(text="[]")
        self.b1_label.configure(text="[]")
        self.b2_label.configure(text="[]")
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", ctk.END)
        self.log_box.configure(state="disabled")

if __name__ == "__main__":
    app = ArcGui()
    app.mainloop()