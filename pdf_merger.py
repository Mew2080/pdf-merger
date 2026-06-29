import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
import pypdf
from typing import List, Tuple
import os


class PDFMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Merger - รวมและเรียงหน้า PDF")
        self.root.geometry("800x600")
        
        self.pdf_files: List[Tuple[str, pypdf.PdfReader]] = []
        self.pages_list: List[Tuple[str, int, int]] = []  # (filename, page_num, original_index)
        
        self.setup_ui()
    
    def setup_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg="#2c3e50", pady=10)
        header_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            header_frame,
            text="PDF Merger - รวมและเรียงหน้า PDF",
            font=("Arial", 16, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title_label.pack()
        
        # Main container
        main_frame = tk.Frame(self.root, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Button frame
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.add_btn = tk.Button(
            button_frame,
            text="เพิ่มไฟล์ PDF",
            command=self.add_pdf_files,
            bg="#3498db",
            fg="white",
            font=("Arial", 10),
            padx=15,
            pady=5
        )
        self.add_btn.pack(side=tk.LEFT, padx=5)
        
        self.clear_btn = tk.Button(
            button_frame,
            text="ล้างทั้งหมด",
            command=self.clear_all,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 10),
            padx=15,
            pady=5
        )
        self.clear_btn.pack(side=tk.LEFT, padx=5)
        
        self.merge_btn = tk.Button(
            button_frame,
            text="รวม PDF",
            command=self.merge_pdfs,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=5
        )
        self.merge_btn.pack(side=tk.RIGHT, padx=5)
        
        # Pages list frame
        list_frame = tk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Listbox with pages
        self.pages_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=("Arial", 10),
            selectmode=tk.SINGLE
        )
        self.pages_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.pages_listbox.yview)
        
        # Bind double-click to remove
        self.pages_listbox.bind("<Double-Button-1>", self.remove_selected_page)
        
        # Control buttons for reordering
        control_frame = tk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.move_up_btn = tk.Button(
            control_frame,
            text="↑ ย้ายขึ้น",
            command=self.move_up,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 9),
            padx=10,
            pady=3
        )
        self.move_up_btn.pack(side=tk.LEFT, padx=5)
        
        self.move_down_btn = tk.Button(
            control_frame,
            text="↓ ย้ายลง",
            command=self.move_down,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 9),
            padx=10,
            pady=3
        )
        self.move_down_btn.pack(side=tk.LEFT, padx=5)
        
        self.remove_btn = tk.Button(
            control_frame,
            text="ลบหน้าที่เลือก",
            command=self.remove_selected_page,
            bg="#e67e22",
            fg="white",
            font=("Arial", 9),
            padx=10,
            pady=3
        )
        self.remove_btn.pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = tk.Label(
            main_frame,
            text="พร้อมใช้งาน - เพิ่มไฟล์ PDF เพื่อเริ่มต้น",
            font=("Arial", 9),
            fg="#7f8c8d",
            anchor=tk.W
        )
        self.status_label.pack(fill=tk.X, pady=(10, 0))
    
    def add_pdf_files(self):
        files = filedialog.askopenfilenames(
            title="เลือกไฟล์ PDF",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if not files:
            return
        
        added_count = 0
        for file_path in files:
            try:
                reader = pypdf.PdfReader(file_path)
                filename = Path(file_path).name
                
                # Add all pages from this PDF
                for page_num in range(len(reader.pages)):
                    page_display = f"{filename} - หน้า {page_num + 1}"
                    self.pages_list.append((file_path, page_num, len(self.pages_list)))
                    self.pages_listbox.insert(tk.END, page_display)
                    added_count += 1
                
                # Store reader if not already stored
                if file_path not in [f[0] for f in self.pdf_files]:
                    self.pdf_files.append((file_path, reader))
                
                self.update_status(f"เพิ่ม {added_count} หน้า จาก {len(files)} ไฟล์")
                
            except Exception as e:
                messagebox.showerror("ข้อผิดพลาด", f"ไม่สามารถเปิดไฟล์ {Path(file_path).name}:\n{str(e)}")
        
        if added_count > 0:
            self.update_status(f"เพิ่ม {added_count} หน้าเรียบร้อย - รวมทั้งหมด {len(self.pages_list)} หน้า")
    
    def clear_all(self):
        if messagebox.askyesno("ยืนยัน", "ต้องการล้างรายการทั้งหมดหรือไม่?"):
            self.pdf_files.clear()
            self.pages_list.clear()
            self.pages_listbox.delete(0, tk.END)
            self.update_status("ล้างข้อมูลเรียบร้อย")
    
    def move_up(self):
        selected = self.pages_listbox.curselection()
        if not selected or selected[0] == 0:
            return
        
        index = selected[0]
        # Swap in list
        self.pages_list[index], self.pages_list[index - 1] = \
            self.pages_list[index - 1], self.pages_list[index]
        
        # Update listbox
        item = self.pages_listbox.get(index)
        self.pages_listbox.delete(index)
        self.pages_listbox.insert(index - 1, item)
        self.pages_listbox.selection_set(index - 1)
        self.update_status("ย้ายหน้าขึ้นแล้ว")
    
    def move_down(self):
        selected = self.pages_listbox.curselection()
        if not selected or selected[0] == len(self.pages_list) - 1:
            return
        
        index = selected[0]
        # Swap in list
        self.pages_list[index], self.pages_list[index + 1] = \
            self.pages_list[index + 1], self.pages_list[index]
        
        # Update listbox
        item = self.pages_listbox.get(index)
        self.pages_listbox.delete(index)
        self.pages_listbox.insert(index + 1, item)
        self.pages_listbox.selection_set(index + 1)
        self.update_status("ย้ายหน้าลงแล้ว")
    
    def remove_selected_page(self, event=None):
        selected = self.pages_listbox.curselection()
        if not selected:
            return
        
        index = selected[0]
        self.pages_list.pop(index)
        self.pages_listbox.delete(index)
        
        # Select next item if available
        if index < self.pages_listbox.size():
            self.pages_listbox.selection_set(index)
        elif self.pages_listbox.size() > 0:
            self.pages_listbox.selection_set(index - 1)
        
        self.update_status(f"ลบหน้าแล้ว - เหลือ {len(self.pages_list)} หน้า")
    
    def merge_pdfs(self):
        if not self.pages_list:
            messagebox.showwarning("คำเตือน", "ไม่มีหน้าที่จะรวม กรุณาเพิ่มไฟล์ PDF ก่อน")
            return
        
        # Ask for output file
        output_file = filedialog.asksaveasfilename(
            title="บันทึกไฟล์ PDF ที่รวมแล้ว",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if not output_file:
            return
        
        try:
            self.update_status("กำลังรวม PDF...")
            self.root.update()
            
            writer = pypdf.PdfWriter()
            
            # Create a dictionary to cache readers
            readers_cache = {}
            
            for file_path, page_num, _ in self.pages_list:
                # Get or create reader
                if file_path not in readers_cache:
                    readers_cache[file_path] = pypdf.PdfReader(file_path)
                
                reader = readers_cache[file_path]
                writer.add_page(reader.pages[page_num])
            
            # Write output file
            with open(output_file, 'wb') as output:
                writer.write(output)
            
            self.update_status(f"รวม PDF เรียบร้อย! บันทึกที่: {Path(output_file).name}")
            messagebox.showinfo("สำเร็จ", f"รวม PDF เรียบร้อยแล้ว!\n\nบันทึกที่:\n{output_file}\n\nจำนวนหน้า: {len(self.pages_list)} หน้า")
            
        except Exception as e:
            messagebox.showerror("ข้อผิดพลาด", f"เกิดข้อผิดพลาดในการรวม PDF:\n{str(e)}")
            self.update_status("เกิดข้อผิดพลาด")
    
    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.update_idletasks()


def main():
    root = tk.Tk()
    app = PDFMergerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

