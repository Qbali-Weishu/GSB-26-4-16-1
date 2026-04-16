import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
import os


class FinanceTool:
    def __init__(self, root):
        self.root = root
        self.root.title("财务金额大写转换工具")
        self.root.geometry("700x650")
        self.root.resizable(True, True)
        
        self.file_path = None
        self.df = None
        self.selected_columns = []
        
        self.create_widgets()
    
    def create_widgets(self):
        padding_options = {'padx': 10, 'pady': 10}
        
        file_frame = ttk.LabelFrame(self.root, text="文件选择", padding=10)
        file_frame.pack(fill='x', **padding_options)
        
        self.file_label = ttk.Label(file_frame, text="未选择文件", foreground='gray')
        self.file_label.pack(side='left', padx=5)
        
        ttk.Button(file_frame, text="选择文件", command=self.select_file).pack(side='right', padx=5)
        
        column_frame = ttk.LabelFrame(self.root, text="选择金额列", padding=10)
        column_frame.pack(fill='both', expand=True, **padding_options)
        
        self.column_listbox = tk.Listbox(column_frame, selectmode='multiple', height=8)
        self.column_listbox.pack(fill='both', expand=True, padx=5, pady=5)
        
        column_btn_frame = ttk.Frame(column_frame)
        column_btn_frame.pack(fill='x', pady=5)
        
        ttk.Button(column_btn_frame, text="全选", command=self.select_all_columns).pack(side='left', padx=5)
        ttk.Button(column_btn_frame, text="取消全选", command=self.deselect_all_columns).pack(side='left', padx=5)
        
        output_frame = ttk.LabelFrame(self.root, text="输出设置", padding=10)
        output_frame.pack(fill='x', **padding_options)
        
        name_frame = ttk.Frame(output_frame)
        name_frame.pack(fill='x', pady=5)
        
        ttk.Label(name_frame, text="输出文件名:").pack(side='left', padx=5)
        self.output_name = ttk.Entry(name_frame)
        self.output_name.pack(side='left', fill='x', expand=True, padx=5)
        self.output_name.insert(0, "output")
        
        ttk.Label(name_frame, text="格式:").pack(side='left', padx=5)
        self.file_format = ttk.Combobox(name_frame, values=['.xlsx', '.csv'], width=6)
        self.file_format.set('.xlsx')
        self.file_format.pack(side='left', padx=5)
        
        path_frame = ttk.Frame(output_frame)
        path_frame.pack(fill='x', pady=5)
        
        self.path_label = ttk.Label(path_frame, text="未选择输出目录", foreground='gray')
        self.path_label.pack(side='left', fill='x', expand=True, padx=5)
        
        ttk.Button(path_frame, text="选择目录", command=self.select_output_dir).pack(side='right', padx=5)
        
        self.output_dir = None
        
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill='x', **padding_options)
        
        ttk.Button(btn_frame, text="开始转换", command=self.process_data, width=20).pack(pady=10)
        
        progress_frame = ttk.LabelFrame(self.root, text="进度", padding=10)
        progress_frame.pack(fill='x', **padding_options)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill='x')
        
        self.status_label = ttk.Label(progress_frame, text="就绪", foreground='gray')
        self.status_label.pack(pady=5)
    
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
            self.file_label.config(text=os.path.basename(file_path), foreground='black')
            self.load_columns()
    
    def load_columns(self):
        try:
            ext = os.path.splitext(self.file_path)[1].lower()
            
            if ext == '.xlsx':
                self.df = pd.read_excel(self.file_path)
            elif ext == '.csv':
                self.df = pd.read_csv(self.file_path, encoding='utf-8')
            else:
                messagebox.showerror("错误", "不支持的文件格式")
                return
            
            self.column_listbox.delete(0, tk.END)
            for col in self.df.columns:
                self.column_listbox.insert(tk.END, col)
            
            self.status_label.config(text=f"已加载文件，共 {len(self.df)} 行数据")
            
        except Exception as e:
            messagebox.showerror("错误", f"读取文件失败: {str(e)}")
    
    def select_all_columns(self):
        self.column_listbox.select_set(0, tk.END)
    
    def deselect_all_columns(self):
        self.column_listbox.select_clear(0, tk.END)
    
    def select_output_dir(self):
        dir_path = filedialog.askdirectory(title='选择输出目录')
        if dir_path:
            self.output_dir = dir_path
            self.path_label.config(text=dir_path, foreground='black')
    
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
        
        selected_indices = self.column_listbox.curselection()
        if not selected_indices:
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
            
            selected_columns = [self.column_listbox.get(i) for i in selected_indices]
            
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
    
    style = ttk.Style()
    style.theme_use('clam')
    
    app = FinanceTool(root)
    root.mainloop()


if __name__ == '__main__':
    main()
