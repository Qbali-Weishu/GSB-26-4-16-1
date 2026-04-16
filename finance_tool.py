import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
import os


class FinanceTool:
    def __init__(self, root):
        self.root = root
        self.root.title("财务金额大写转换工具")
        self.root.geometry("1400x800")
        self.root.resizable(True, True)
        
        self.file_path = None
        self.df = None
        self.selected_columns = []
        self.tree_columns = []
        
        self.setup_styles()
        self.create_layout()
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        colors = {
            'bg_main': '#f5f7fa',
            'bg_card': '#ffffff',
            'bg_sidebar': '#2c3e50',
            'bg_sidebar_hover': '#34495e',
            'text_main': '#2c3e50',
            'text_light': '#7f8c8d',
            'text_white': '#ecf0f1',
            'accent': '#3498db',
            'accent_hover': '#2980b9',
            'success': '#27ae60',
            'success_hover': '#219a52',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'border': '#e0e6ed',
        }
        
        self.colors = colors
        
        style.configure('Main.TFrame', background=colors['bg_main'])
        
        style.configure('Card.TFrame', background=colors['bg_card'])
        style.configure('Card.TLabelframe', background=colors['bg_card'])
        style.configure('Card.TLabelframe.Label', 
                       background=colors['bg_card'],
                       foreground=colors['text_main'],
                       font=('Microsoft YaHei UI', 12, 'bold'))
        
        style.configure('Accent.TButton',
                       background=colors['accent'],
                       foreground='white',
                       font=('Microsoft YaHei UI', 11),
                       padding=(20, 10))
        style.map('Accent.TButton',
                 background=[('active', colors['accent_hover']), ('pressed', colors['accent_hover'])])
        
        style.configure('Success.TButton',
                       background=colors['success'],
                       foreground='white',
                       font=('Microsoft YaHei UI', 11, 'bold'),
                       padding=(30, 12))
        style.map('Success.TButton',
                 background=[('active', colors['success_hover']), ('pressed', colors['success_hover'])])
        
        style.configure('Secondary.TButton',
                       background=colors['bg_card'],
                       foreground=colors['text_main'],
                       font=('Microsoft YaHei UI', 10),
                       padding=(15, 8),
                       relief='solid',
                       borderwidth=1)
        style.map('Secondary.TButton',
                 background=[('active', colors['bg_main'])],
                 relief=[('pressed', 'sunken')])
        
        style.configure('Title.TLabel',
                       background=colors['bg_card'],
                       foreground=colors['text_main'],
                       font=('Microsoft YaHei UI', 14, 'bold'))
        
        style.configure('Subtitle.TLabel',
                       background=colors['bg_card'],
                       foreground=colors['text_light'],
                       font=('Microsoft YaHei UI', 10))
        
        style.configure('Info.TLabel',
                       background=colors['bg_card'],
                       foreground=colors['accent'],
                       font=('Microsoft YaHei UI', 10))
        
        style.configure('Treeview',
                       background=colors['bg_card'],
                       foreground=colors['text_main'],
                       fieldbackground=colors['bg_card'],
                       rowheight=30,
                       font=('Microsoft YaHei UI', 10),
                       borderwidth=0,
                       relief='flat')
        
        style.configure('Treeview.Heading',
                       background=colors['bg_main'],
                       foreground=colors['text_main'],
                       font=('Microsoft YaHei UI', 10, 'bold'),
                       padding=(10, 8),
                       relief='flat')
        
        style.map('Treeview',
                 background=[('selected', colors['accent'])],
                 foreground=[('selected', 'white')])
        
        style.configure('Custom.Horizontal.TProgressbar',
                       background=colors['accent'],
                       troughcolor=colors['bg_main'],
                       borderwidth=0,
                       relief='flat')
        
        style.configure('Checkbutton.TCheckbutton',
                       background=colors['bg_card'],
                       foreground=colors['text_main'],
                       font=('Microsoft YaHei UI', 10))
        
        style.configure('Card.TEntry',
                       fieldbackground=colors['bg_main'],
                       foreground=colors['text_main'],
                       borderwidth=1,
                       relief='solid',
                       padding=(10, 8),
                       font=('Microsoft YaHei UI', 10))
        
        style.configure('Card.TCombobox',
                       fieldbackground=colors['bg_main'],
                       foreground=colors['text_main'],
                       background=colors['bg_card'],
                       borderwidth=1,
                       relief='solid',
                       padding=(10, 8),
                       font=('Microsoft YaHei UI', 10))
    
    def create_layout(self):
        self.root.configure(background=self.colors['bg_main'])
        
        main_container = ttk.Frame(self.root, style='Main.TFrame', padding=20)
        main_container.pack(fill='both', expand=True)
        
        paned_window = ttk.PanedWindow(main_container, orient='horizontal')
        paned_window.pack(fill='both', expand=True)
        
        left_panel = ttk.Frame(paned_window, style='Card.TFrame', padding=0)
        right_panel = ttk.Frame(paned_window, style='Main.TFrame', padding=0)
        
        paned_window.add(left_panel, weight=3)
        paned_window.add(right_panel, weight=1)
        
        self.create_preview_panel(left_panel)
        self.create_control_panel(right_panel)
    
    def create_preview_panel(self, parent):
        header_frame = ttk.Frame(parent, style='Card.TFrame', padding=(20, 15))
        header_frame.pack(fill='x')
        
        title_frame = ttk.Frame(header_frame, style='Card.TFrame')
        title_frame.pack(fill='x')
        
        ttk.Label(title_frame, text="数据预览", style='Title.TLabel').pack(side='left')
        
        self.file_info_label = ttk.Label(title_frame, text="请选择文件开始", style='Subtitle.TLabel')
        self.file_info_label.pack(side='right')
        
        ttk.Separator(parent, orient='horizontal').pack(fill='x')
        
        tree_frame = ttk.Frame(parent, style='Card.TFrame')
        tree_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        tree_scroll_y = ttk.Scrollbar(tree_frame, orient='vertical')
        tree_scroll_x = ttk.Scrollbar(tree_frame, orient='horizontal')
        
        self.tree = ttk.Treeview(tree_frame,
                                  yscrollcommand=tree_scroll_y.set,
                                  xscrollcommand=tree_scroll_x.set,
                                  show='headings',
                                  selectmode='none')
        
        tree_scroll_y.config(command=self.tree.yview)
        tree_scroll_x.config(command=self.tree.xview)
        
        tree_scroll_y.pack(side='right', fill='y')
        tree_scroll_x.pack(side='bottom', fill='x')
        self.tree.pack(side='left', fill='both', expand=True)
        
        footer_frame = ttk.Frame(parent, style='Card.TFrame', padding=(20, 10))
        footer_frame.pack(fill='x')
        
        self.row_count_label = ttk.Label(footer_frame, text="", style='Info.TLabel')
        self.row_count_label.pack(side='left')
        
        self.col_count_label = ttk.Label(footer_frame, text="", style='Info.TLabel')
        self.col_count_label.pack(side='right')
    
    def create_control_panel(self, parent):
        canvas = tk.Canvas(parent, bg=self.colors['bg_main'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='Main.TFrame')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=400)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        
        inner_frame = ttk.Frame(scrollable_frame, style='Main.TFrame', padding=10)
        inner_frame.pack(fill='both', expand=True)
        
        self.create_file_section(inner_frame)
        self.create_column_section(inner_frame)
        self.create_output_section(inner_frame)
        self.create_action_section(inner_frame)
    
    def create_file_section(self, parent):
        file_frame = ttk.LabelFrame(parent, text="文件选择", style='Card.TLabelframe', padding=15)
        file_frame.pack(fill='x', pady=(0, 15))
        
        file_content = ttk.Frame(file_frame, style='Card.TFrame')
        file_content.pack(fill='x')
        
        self.selected_file_label = ttk.Label(file_content, text="未选择文件", style='Subtitle.TLabel')
        self.selected_file_label.pack(side='left', fill='x', expand=True)
        
        ttk.Button(file_content, text="浏览", style='Accent.TButton', 
                  command=self.select_file, width=8).pack(side='right')
    
    def create_column_section(self, parent):
        column_frame = ttk.LabelFrame(parent, text="选择金额列", style='Card.TLabelframe', padding=15)
        column_frame.pack(fill='x', pady=(0, 15))
        
        btn_frame = ttk.Frame(column_frame, style='Card.TFrame')
        btn_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Button(btn_frame, text="全选", style='Secondary.TButton',
                  command=self.select_all_columns, width=8).pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="取消全选", style='Secondary.TButton',
                  command=self.deselect_all_columns, width=8).pack(side='left')
        
        list_frame = ttk.Frame(column_frame, style='Card.TFrame')
        list_frame.pack(fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.checkbox_frame = ttk.Frame(list_frame, style='Card.TFrame')
        self.checkbox_frame.pack(fill='both', expand=True)
        
        self.column_vars = {}
        self.column_checkboxes = {}
    
    def create_output_section(self, parent):
        output_frame = ttk.LabelFrame(parent, text="输出设置", style='Card.TLabelframe', padding=15)
        output_frame.pack(fill='x', pady=(0, 15))
        
        name_frame = ttk.Frame(output_frame, style='Card.TFrame')
        name_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(name_frame, text="文件名:", style='Subtitle.TLabel').pack(side='left', padx=(0, 10))
        
        self.output_name = ttk.Entry(name_frame, style='Card.TEntry')
        self.output_name.pack(side='left', fill='x', expand=True)
        self.output_name.insert(0, "output")
        
        format_frame = ttk.Frame(output_frame, style='Card.TFrame')
        format_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(format_frame, text="输出格式:", style='Subtitle.TLabel').pack(side='left', padx=(0, 10))
        
        self.file_format = ttk.Combobox(format_frame, values=['.xlsx', '.csv'], 
                                        style='Card.TCombobox', width=10, state='readonly')
        self.file_format.set('.xlsx')
        self.file_format.pack(side='left')
        
        path_frame = ttk.Frame(output_frame, style='Card.TFrame')
        path_frame.pack(fill='x')
        
        self.selected_path_label = ttk.Label(path_frame, text="未选择输出目录", style='Subtitle.TLabel')
        self.selected_path_label.pack(side='left', fill='x', expand=True)
        
        ttk.Button(path_frame, text="浏览", style='Accent.TButton',
                  command=self.select_output_dir, width=8).pack(side='right')
        
        self.output_dir = None
    
    def create_action_section(self, parent):
        action_frame = ttk.LabelFrame(parent, text="操作", style='Card.TLabelframe', padding=15)
        action_frame.pack(fill='x', pady=(0, 15))
        
        progress_frame = ttk.Frame(action_frame, style='Card.TFrame')
        progress_frame.pack(fill='x', pady=(0, 10))
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, 
                                             maximum=100, style='Custom.Horizontal.TProgressbar')
        self.progress_bar.pack(fill='x')
        
        self.status_label = ttk.Label(action_frame, text="就绪", style='Info.TLabel')
        self.status_label.pack(pady=(0, 15))
        
        self.process_btn = ttk.Button(action_frame, text="开始转换", style='Success.TButton',
                                      command=self.process_data)
        self.process_btn.pack(fill='x')
    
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
            self.selected_file_label.config(text=os.path.basename(file_path))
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
            
            self.file_info_label.config(text=f"已加载: {os.path.basename(self.file_path)}")
            self.row_count_label.config(text=f"共 {len(self.df)} 行")
            self.col_count_label.config(text=f"共 {len(self.df.columns)} 列")
            
            self.update_treeview()
            self.update_column_checkboxes()
            
            self.status_label.config(text="文件已加载，请选择要转换的列")
            
        except Exception as e:
            messagebox.showerror("错误", f"读取文件失败: {str(e)}")
    
    def update_treeview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        columns = list(self.df.columns)
        self.tree['columns'] = columns
        
        for col in columns:
            self.tree.heading(col, text=col, anchor='w')
            self.tree.column(col, width=120, minwidth=80, anchor='w')
        
        preview_rows = self.df.head(100)
        for _, row in preview_rows.iterrows():
            values = [str(v) if pd.notna(v) else '' for v in row]
            self.tree.insert('', 'end', values=values)
    
    def update_column_checkboxes(self):
        for widget in self.checkbox_frame.winfo_children():
            widget.destroy()
        
        self.column_vars = {}
        self.column_checkboxes = {}
        
        for col in self.df.columns:
            var = tk.BooleanVar()
            self.column_vars[col] = var
            
            cb = ttk.Checkbutton(self.checkbox_frame, text=col, variable=var,
                                style='Checkbutton.TCheckbutton')
            cb.pack(anchor='w', pady=2)
            self.column_checkboxes[col] = cb
    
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
            self.selected_path_label.config(text=dir_path)
    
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
            self.progress_var.set(0)
            self.status_label.config(text="正在处理...")
            self.root.update()
            
            result_df = self.df.copy()
            
            total = len(selected_columns) * len(result_df)
            current = 0
            
            for col in selected_columns:
                new_col_name = f"{col}_中文大写"
                result_df[new_col_name] = result_df[col].apply(lambda x: self.number_to_chinese(x))
                
                current += len(result_df)
                progress = (current / total) * 80
                self.progress_var.set(progress)
                self.root.update()
            
            file_format = self.file_format.get()
            output_path = os.path.join(self.output_dir, output_name + file_format)
            
            if file_format == '.xlsx':
                result_df.to_excel(output_path, index=False, engine='openpyxl')
            else:
                result_df.to_csv(output_path, index=False, encoding='utf-8-sig')
            
            self.progress_var.set(100)
            self.status_label.config(text="转换完成！")
            
            messagebox.showinfo("成功", f"文件已保存至:\n{output_path}")
            
        except Exception as e:
            messagebox.showerror("错误", f"处理失败: {str(e)}")
            self.status_label.config(text="处理失败")


def main():
    root = tk.Tk()
    
    app = FinanceTool(root)
    root.mainloop()


if __name__ == '__main__':
    main()
