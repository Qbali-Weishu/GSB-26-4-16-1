import customtkinter as ctk
from tkinter import filedialog, messagebox
from tkinter import ttk
import pandas as pd
import os


class FinanceTool:
    def __init__(self, root):
        self.root = root
        self.root.title("财务金额大写转换工具")
        self.root.geometry("1600x900")
        self.root.minsize(1400, 800)
        
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        self.file_path = None
        self.df = None
        self.selected_columns = []
        self.column_vars = {}
        
        self.colors = {
            'bg': '#f8fafc',
            'card_bg': '#ffffff',
            'sidebar_bg': '#1e293b',
            'sidebar_hover': '#334155',
            'text_primary': '#0f172a',
            'text_secondary': '#64748b',
            'text_sidebar': '#f1f5f9',
            'accent': '#3b82f6',
            'accent_hover': '#2563eb',
            'success': '#22c55e',
            'success_hover': '#16a34a',
            'warning': '#f59e0b',
            'danger': '#ef4444',
            'border': '#e2e8f0',
            'table_header_bg': '#f1f5f9',
            'table_odd_bg': '#ffffff',
            'table_even_bg': '#f8fafc',
        }
        
        self.create_layout()
    
    def create_layout(self):
        self.root.configure(fg_color=self.colors['bg'])
        
        main_container = ctk.CTkFrame(self.root, fg_color=self.colors['bg'], corner_radius=0)
        main_container.pack(fill="both", expand=True, padx=30, pady=30)
        
        main_container.grid_columnconfigure(0, weight=3)
        main_container.grid_columnconfigure(1, weight=0)
        main_container.grid_columnconfigure(2, weight=1)
        main_container.grid_rowconfigure(0, weight=1)
        
        left_frame = ctk.CTkFrame(main_container, fg_color=self.colors['card_bg'], corner_radius=16)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        
        separator = ctk.CTkFrame(main_container, fg_color=self.colors['border'], width=2)
        separator.grid(row=0, column=1, sticky="ns")
        
        right_frame = ctk.CTkFrame(main_container, fg_color=self.colors['card_bg'], corner_radius=16)
        right_frame.grid(row=0, column=2, sticky="nsew", padx=(15, 0))
        
        self.create_preview_panel(left_frame)
        self.create_control_panel(right_frame)
    
    def create_preview_panel(self, parent):
        header = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        header.pack(fill="x", padx=25, pady=(25, 15))
        
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(fill="x")
        
        title = ctk.CTkLabel(
            title_frame,
            text="数据预览",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=self.colors['text_primary']
        )
        title.pack(side="left")
        
        self.file_info_label = ctk.CTkLabel(
            title_frame,
            text="请选择文件开始",
            font=ctk.CTkFont(size=13),
            text_color=self.colors['text_secondary']
        )
        self.file_info_label.pack(side="right")
        
        stats_frame = ctk.CTkFrame(header, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(10, 0))
        
        self.row_stat = ctk.CTkLabel(
            stats_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=self.colors['accent']
        )
        self.row_stat.pack(side="left")
        
        self.col_stat = ctk.CTkLabel(
            stats_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=self.colors['accent']
        )
        self.col_stat.pack(side="right")
        
        separator = ctk.CTkFrame(parent, fg_color=self.colors['border'], height=1)
        separator.pack(fill="x", padx=25)
        
        tree_container = ctk.CTkFrame(parent, fg_color="transparent")
        tree_container.pack(fill="both", expand=True, padx=25, pady=20)
        
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure(
            'Custom.Treeview',
            background=self.colors['card_bg'],
            foreground=self.colors['text_primary'],
            fieldbackground=self.colors['card_bg'],
            rowheight=38,
            font=('SF Pro Display', 12),
            borderwidth=0,
            relief='flat'
        )
        
        style.configure(
            'Custom.Treeview.Heading',
            background=self.colors['table_header_bg'],
            foreground=self.colors['text_primary'],
            font=('SF Pro Display', 12, 'bold'),
            padding=(15, 12),
            borderwidth=0,
            relief='flat'
        )
        
        style.map(
            'Custom.Treeview',
            background=[('selected', self.colors['accent'])],
            foreground=[('selected', '#ffffff')]
        )
        
        style.layout(
            'Custom.Treeview',
            [('Custom.Treeview.treearea', {'sticky': 'nswe'})]
        )
        
        tree_scroll_y = ctk.CTkScrollbar(tree_container, orientation="vertical")
        tree_scroll_x = ctk.CTkScrollbar(tree_container, orientation="horizontal")
        
        self.tree = ttk.Treeview(
            tree_container,
            yscrollcommand=tree_scroll_y.set,
            xscrollcommand=tree_scroll_x.set,
            show='headings',
            selectmode='none',
            style='Custom.Treeview'
        )
        
        tree_scroll_y.configure(command=self.tree.yview)
        tree_scroll_x.configure(command=self.tree.xview)
        
        tree_scroll_x.pack(side="bottom", fill="x", pady=(5, 0))
        tree_scroll_y.pack(side="right", fill="y", padx=(5, 0))
        self.tree.pack(side="left", fill="both", expand=True)
    
    def create_control_panel(self, parent):
        canvas = ctk.CTkCanvas(
            parent,
            bg=self.colors['card_bg'],
            highlightthickness=0
        )
        scrollbar = ctk.CTkScrollbar(parent, orientation="vertical", command=canvas.yview)
        scrollable_frame = ctk.CTkFrame(canvas, fg_color="transparent")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=380)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=25)
        canvas.pack(side="left", fill="both", expand=True, padx=(25, 0), pady=25)
        
        inner_frame = ctk.CTkFrame(scrollable_frame, fg_color="transparent")
        inner_frame.pack(fill="both", expand=True)
        
        title = ctk.CTkLabel(
            inner_frame,
            text="操作面板",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.colors['text_primary']
        )
        title.pack(anchor="w", pady=(0, 20))
        
        self.create_file_section(inner_frame)
        self.create_column_section(inner_frame)
        self.create_output_section(inner_frame)
        self.create_action_section(inner_frame)
    
    def create_file_section(self, parent):
        section = ctk.CTkFrame(parent, fg_color=self.colors['bg'], corner_radius=12)
        section.pack(fill="x", pady=(0, 15))
        
        header = ctk.CTkFrame(section, fg_color="transparent")
        header.pack(fill="x", padx=18, pady=(18, 12))
        
        title = ctk.CTkLabel(
            header,
            text="📁 文件选择",
            font=ctk.CTkFont(size=15, weight="semibold"),
            text_color=self.colors['text_primary']
        )
        title.pack(side="left")
        
        content = ctk.CTkFrame(section, fg_color="transparent")
        content.pack(fill="x", padx=18, pady=(0, 18))
        
        file_info_frame = ctk.CTkFrame(content, fg_color="transparent")
        file_info_frame.pack(fill="x", pady=(0, 12))
        
        self.selected_file_label = ctk.CTkLabel(
            file_info_frame,
            text="未选择文件",
            font=ctk.CTkFont(size=13),
            text_color=self.colors['text_secondary']
        )
        self.selected_file_label.pack(side="left")
        
        browse_btn = ctk.CTkButton(
            content,
            text="选择文件",
            font=ctk.CTkFont(size=14, weight="medium"),
            height=42,
            corner_radius=10,
            fg_color=self.colors['accent'],
            hover_color=self.colors['accent_hover'],
            command=self.select_file
        )
        browse_btn.pack(fill="x")
    
    def create_column_section(self, parent):
        section = ctk.CTkFrame(parent, fg_color=self.colors['bg'], corner_radius=12)
        section.pack(fill="x", pady=(0, 15))
        
        header = ctk.CTkFrame(section, fg_color="transparent")
        header.pack(fill="x", padx=18, pady=(18, 12))
        
        title = ctk.CTkLabel(
            header,
            text="📊 选择金额列",
            font=ctk.CTkFont(size=15, weight="semibold"),
            text_color=self.colors['text_primary']
        )
        title.pack(side="left")
        
        btn_frame = ctk.CTkFrame(section, fg_color="transparent")
        btn_frame.pack(fill="x", padx=18, pady=(0, 12))
        
        select_all_btn = ctk.CTkButton(
            btn_frame,
            text="全选",
            font=ctk.CTkFont(size=12),
            height=32,
            corner_radius=8,
            fg_color="transparent",
            border_width=1,
            border_color=self.colors['border'],
            text_color=self.colors['text_primary'],
            hover_color=self.colors['bg'],
            command=self.select_all_columns,
            width=70
        )
        select_all_btn.pack(side="left", padx=(0, 8))
        
        deselect_all_btn = ctk.CTkButton(
            btn_frame,
            text="取消全选",
            font=ctk.CTkFont(size=12),
            height=32,
            corner_radius=8,
            fg_color="transparent",
            border_width=1,
            border_color=self.colors['border'],
            text_color=self.colors['text_primary'],
            hover_color=self.colors['bg'],
            command=self.deselect_all_columns,
            width=70
        )
        deselect_all_btn.pack(side="left")
        
        checkbox_container = ctk.CTkFrame(section, fg_color=self.colors['card_bg'], corner_radius=8)
        checkbox_container.pack(fill="x", padx=18, pady=(0, 18))
        
        self.checkbox_frame = ctk.CTkFrame(checkbox_container, fg_color="transparent")
        self.checkbox_frame.pack(fill="x", padx=12, pady=12)
        
        placeholder = ctk.CTkLabel(
            self.checkbox_frame,
            text="请先选择文件",
            font=ctk.CTkFont(size=12),
            text_color=self.colors['text_secondary']
        )
        placeholder.pack(pady=20)
    
    def create_output_section(self, parent):
        section = ctk.CTkFrame(parent, fg_color=self.colors['bg'], corner_radius=12)
        section.pack(fill="x", pady=(0, 15))
        
        header = ctk.CTkFrame(section, fg_color="transparent")
        header.pack(fill="x", padx=18, pady=(18, 12))
        
        title = ctk.CTkLabel(
            header,
            text="💾 输出设置",
            font=ctk.CTkFont(size=15, weight="semibold"),
            text_color=self.colors['text_primary']
        )
        title.pack(side="left")
        
        content = ctk.CTkFrame(section, fg_color="transparent")
        content.pack(fill="x", padx=18, pady=(0, 18))
        
        name_frame = ctk.CTkFrame(content, fg_color="transparent")
        name_frame.pack(fill="x", pady=(0, 12))
        
        name_label = ctk.CTkLabel(
            name_frame,
            text="文件名:",
            font=ctk.CTkFont(size=13),
            text_color=self.colors['text_secondary']
        )
        name_label.pack(side="left", padx=(0, 10))
        
        self.output_name = ctk.CTkEntry(
            name_frame,
            placeholder_text="输入文件名",
            font=ctk.CTkFont(size=13),
            height=40,
            corner_radius=8,
            border_width=1,
            border_color=self.colors['border'],
            fg_color=self.colors['card_bg'],
            text_color=self.colors['text_primary'],
            placeholder_text_color=self.colors['text_secondary']
        )
        self.output_name.pack(side="left", fill="x", expand=True)
        self.output_name.insert(0, "output")
        
        format_frame = ctk.CTkFrame(content, fg_color="transparent")
        format_frame.pack(fill="x", pady=(0, 12))
        
        format_label = ctk.CTkLabel(
            format_frame,
            text="输出格式:",
            font=ctk.CTkFont(size=13),
            text_color=self.colors['text_secondary']
        )
        format_label.pack(side="left", padx=(0, 10))
        
        self.file_format = ctk.CTkComboBox(
            format_frame,
            values=['.xlsx', '.csv'],
            font=ctk.CTkFont(size=13),
            height=40,
            corner_radius=8,
            border_width=1,
            border_color=self.colors['border'],
            fg_color=self.colors['card_bg'],
            text_color=self.colors['text_primary'],
            button_color=self.colors['accent'],
            button_hover_color=self.colors['accent_hover'],
            dropdown_fg_color=self.colors['card_bg'],
            dropdown_hover_color=self.colors['bg'],
            dropdown_text_color=self.colors['text_primary'],
            state='readonly'
        )
        self.file_format.set('.xlsx')
        self.file_format.pack(side="left")
        
        path_frame = ctk.CTkFrame(content, fg_color="transparent")
        path_frame.pack(fill="x", pady=(0, 12))
        
        self.selected_path_label = ctk.CTkLabel(
            path_frame,
            text="未选择输出目录",
            font=ctk.CTkFont(size=13),
            text_color=self.colors['text_secondary']
        )
        self.selected_path_label.pack(side="left", fill="x", expand=True)
        
        browse_path_btn = ctk.CTkButton(
            path_frame,
            text="浏览",
            font=ctk.CTkFont(size=13),
            height=40,
            corner_radius=8,
            fg_color=self.colors['accent'],
            hover_color=self.colors['accent_hover'],
            command=self.select_output_dir,
            width=80
        )
        browse_path_btn.pack(side="right", padx=(10, 0))
        
        self.output_dir = None
    
    def create_action_section(self, parent):
        section = ctk.CTkFrame(parent, fg_color=self.colors['bg'], corner_radius=12)
        section.pack(fill="x")
        
        header = ctk.CTkFrame(section, fg_color="transparent")
        header.pack(fill="x", padx=18, pady=(18, 12))
        
        title = ctk.CTkLabel(
            header,
            text="⚡ 操作",
            font=ctk.CTkFont(size=15, weight="semibold"),
            text_color=self.colors['text_primary']
        )
        title.pack(side="left")
        
        content = ctk.CTkFrame(section, fg_color="transparent")
        content.pack(fill="x", padx=18, pady=(0, 18))
        
        progress_frame = ctk.CTkFrame(content, fg_color="transparent")
        progress_frame.pack(fill="x", pady=(0, 12))
        
        self.progress_bar = ctk.CTkProgressBar(
            progress_frame,
            height=8,
            corner_radius=4,
            fg_color=self.colors['border'],
            progress_color=self.colors['accent']
        )
        self.progress_bar.pack(fill="x")
        self.progress_bar.set(0)
        
        self.status_label = ctk.CTkLabel(
            content,
            text="就绪",
            font=ctk.CTkFont(size=13),
            text_color=self.colors['text_secondary']
        )
        self.status_label.pack(anchor="w", pady=(0, 15))
        
        self.process_btn = ctk.CTkButton(
            content,
            text="开始转换",
            font=ctk.CTkFont(size=15, weight="bold"),
            height=50,
            corner_radius=12,
            fg_color=self.colors['success'],
            hover_color=self.colors['success_hover'],
            command=self.process_data
        )
        self.process_btn.pack(fill="x")
    
    def select_file(self):
        file_types = [
            ('Excel/CSV文件', '*.xlsx *.csv'),
            ('Excel文件', '*.xlsx'),
            ('CSV文件', '*.csv'),
            ('所有文件', '*.*')
        ]
        
        file_path = filedialog.askopenfilename(
            title='选择数据文件',
            filetypes=file_types
        )
        
        if file_path:
            self.file_path = file_path
            self.selected_file_label.configure(text=os.path.basename(file_path))
            self.load_columns()
    
    def load_columns(self):
        try:
            ext = os.path.splitext(self.file_path)[1].lower()
            
            if ext == '.xlsx':
                self.df = pd.read_excel(self.file_path)
            elif ext == '.csv':
                try:
                    self.df = pd.read_csv(self.file_path, encoding='utf-8')
                except UnicodeDecodeError:
                    self.df = pd.read_csv(self.file_path, encoding='gbk')
            else:
                messagebox.showerror("错误", "不支持的文件格式")
                return
            
            self.file_info_label.configure(text=f"已加载: {os.path.basename(self.file_path)}")
            self.row_stat.configure(text=f"📋 共 {len(self.df)} 行数据")
            self.col_stat.configure(text=f"📊 共 {len(self.df.columns)} 列")
            
            self.update_treeview()
            self.update_column_checkboxes()
            
            self.status_label.configure(text="✅ 文件已加载，请选择要转换的列", text_color=self.colors['success'])
            
        except Exception as e:
            messagebox.showerror("错误", f"读取文件失败: {str(e)}")
    
    def update_treeview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        columns = list(self.df.columns)
        self.tree['columns'] = columns
        
        for col in columns:
            self.tree.heading(col, text=col, anchor='w')
            self.tree.column(col, width=140, minwidth=80, anchor='w')
        
        preview_rows = self.df.head(100)
        for idx, (_, row) in enumerate(preview_rows.iterrows()):
            values = [str(v) if pd.notna(v) else '' for v in row]
            if idx % 2 == 0:
                self.tree.insert('', 'end', values=values, tags=('evenrow',))
            else:
                self.tree.insert('', 'end', values=values, tags=('oddrow',))
        
        self.tree.tag_configure('oddrow', background=self.colors['table_odd_bg'])
        self.tree.tag_configure('evenrow', background=self.colors['table_even_bg'])
    
    def update_column_checkboxes(self):
        for widget in self.checkbox_frame.winfo_children():
            widget.destroy()
        
        self.column_vars = {}
        
        for col in self.df.columns:
            var = ctk.BooleanVar()
            self.column_vars[col] = var
            
            cb = ctk.CTkCheckBox(
                self.checkbox_frame,
                text=col,
                variable=var,
                font=ctk.CTkFont(size=13),
                text_color=self.colors['text_primary'],
                fg_color=self.colors['accent'],
                hover_color=self.colors['accent_hover'],
                border_width=2,
                border_color=self.colors['border'],
                checkbox_width=20,
                checkbox_height=20,
                corner_radius=4
            )
            cb.pack(anchor="w", pady=6)
    
    def select_all_columns(self):
        for var in self.column_vars.values():
            var.set(True)
    
    def deselect_all_columns(self):
        for var in self.column_vars.values():
            var.set(False)
    
    def select_output_dir(self):
        dir_path = filedialog.askdirectory(title='选择输出目录')
        if dir_path:
            self.output_dir = dir_path
            self.selected_path_label.configure(text=dir_path)
    
    def number_to_chinese(self, num):
        if pd.isna(num) or num == '':
            return ''
        
        try:
            num = float(num)
        except (ValueError, TypeError):
            return str(num)
        
        if num == 0:
            return '零元整'
        
        cn_nums = ['零', '壹', '贰', '叁', '肆', '伍', '陆', '柒', '捌', '玖']
        cn_units = ['', '拾', '佰', '仟']
        cn_big_units = ['', '万', '亿', '万亿']
        
        is_negative = num < 0
        num = abs(num)
        
        integer_part = int(num)
        decimal_part = int(round((num - integer_part) * 100))
        
        result = ''
        
        if integer_part > 0:
            integer_str = str(integer_part)
            n = len(integer_str)
            
            groups = []
            for i in range(n, 0, -4):
                start = max(0, i - 4)
                groups.append(integer_str[start:i])
            
            group_results = []
            for i, group in enumerate(groups):
                group_result = ''
                m = len(group)
                zero_flag = False
                
                for j in range(m):
                    digit = int(group[j])
                    if digit == 0:
                        zero_flag = True
                    else:
                        if zero_flag:
                            group_result += '零'
                            zero_flag = False
                        group_result += cn_nums[digit] + cn_units[m - j - 1]
                
                if group_result:
                    group_result += cn_big_units[i]
                    group_results.append(group_result)
            
            result = ''.join(reversed(group_results)) + '元'
        
        if decimal_part == 0:
            result += '整'
        else:
            jiao = decimal_part // 10
            fen = decimal_part % 10
            
            if jiao > 0:
                result += cn_nums[jiao] + '角'
            elif integer_part > 0:
                result += '零'
            
            if fen > 0:
                result += cn_nums[fen] + '分'
        
        if is_negative:
            result = '负' + result
        
        return result
    
    def process_data(self):
        if not self.file_path or self.df is None:
            messagebox.showwarning("警告", "请先选择数据文件")
            return
        
        selected_columns = [col for col, var in self.column_vars.items() if var.get()]
        if not selected_columns:
            messagebox.showwarning("警告", "请选择要转换的金额列")
            return
        
        output_name = self.output_name.get().strip()
        if not output_name:
            messagebox.showwarning("警告", "请输入输出文件名")
            return
        
        if not self.output_dir:
            messagebox.showwarning("警告", "请选择输出目录")
            return
        
        try:
            self.progress_bar.set(0)
            self.status_label.configure(text="🔄 正在处理...", text_color=self.colors['warning'])
            self.root.update()
            
            result_df = self.df.copy()
            
            total = len(selected_columns) * len(result_df)
            current = 0
            
            for col in selected_columns:
                new_col_name = f"{col}_中文大写"
                result_df[new_col_name] = result_df[col].apply(lambda x: self.number_to_chinese(x))
                
                current += len(result_df)
                progress = (current / total) * 0.8
                self.progress_bar.set(progress)
                self.root.update()
            
            file_format = self.file_format.get()
            output_path = os.path.join(self.output_dir, output_name + file_format)
            
            if file_format == '.xlsx':
                result_df.to_excel(output_path, index=False, engine='openpyxl')
            else:
                result_df.to_csv(output_path, index=False, encoding='utf-8-sig')
            
            self.progress_bar.set(1)
            self.status_label.configure(text="✅ 转换完成！", text_color=self.colors['success'])
            
            messagebox.showinfo("成功", f"文件已保存至:\n{output_path}")
            
        except Exception as e:
            messagebox.showerror("错误", f"处理失败: {str(e)}")
            self.status_label.configure(text="❌ 处理失败", text_color=self.colors['danger'])


def main():
    root = ctk.CTk()
    
    app = FinanceTool(root)
    root.mainloop()


if __name__ == '__main__':
    main()
