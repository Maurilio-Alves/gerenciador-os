import sqlite3
import csv
import customtkinter as ctk
from tkinter import messagebox

# --- CONFIGURAÇÃO ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def conectar():
    return sqlite3.connect('oficina.db')

def criar_tabela():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ordens_servico (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            telefone TEXT,
            equipamento TEXT NOT NULL,
            defeito TEXT,
            status TEXT DEFAULT 'Aberto',
            valor_pecas REAL DEFAULT 0.0,
            valor_servico REAL DEFAULT 0.0
        )
    ''')
    conn.commit()
    conn.close()

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Tech-Manager 5.0 - Maurilio Systems")
        self.geometry("850x700")

        ctk.CTkLabel(self, text="GESTÃO FINANCEIRA E DE OS", font=("Arial", 22, "bold")).pack(pady=15)

        # Frame de Entrada
        self.frame_campos = ctk.CTkFrame(self)
        self.frame_campos.pack(pady=10, padx=20, fill="x")

        self.entry_cliente = ctk.CTkEntry(self.frame_campos, placeholder_text="Cliente")
        self.entry_cliente.grid(row=0, column=0, padx=5, pady=5)

        self.entry_tel = ctk.CTkEntry(self.frame_campos, placeholder_text="Telefone")
        self.entry_tel.grid(row=0, column=1, padx=5, pady=5)

        self.entry_equip = ctk.CTkEntry(self.frame_campos, placeholder_text="Equipamento")
        self.entry_equip.grid(row=1, column=0, padx=5, pady=5)

        self.entry_v_pecas = ctk.CTkEntry(self.frame_campos, placeholder_text="Custo Peças (R$)")
        self.entry_v_pecas.grid(row=1, column=1, padx=5, pady=5)

        self.entry_v_serv = ctk.CTkEntry(self.frame_campos, placeholder_text="Mão de Obra (R$)")
        self.entry_v_serv.grid(row=2, column=0, padx=5, pady=5)

        self.entry_def = ctk.CTkEntry(self.frame_campos, placeholder_text="Defeito", width=250)
        self.entry_def.grid(row=2, column=1, padx=5, pady=5)

        # Botões de Ação Principal
        self.btn_salvar = ctk.CTkButton(self, text="SALVAR NOVA OS", fg_color="green", command=self.salvar)
        self.btn_salvar.pack(pady=5)

        # Área de Lista
        self.txt_lista = ctk.CTkTextbox(self, width=800, height=250)
        self.txt_lista.pack(pady=10)

        # Frame de Ações em OS Existente (Finalizar / Deletar)
        self.frame_acoes = ctk.CTkFrame(self)
        self.frame_acoes.pack(pady=10, padx=20, fill="x")

        self.entry_id_acao = ctk.CTkEntry(self.frame_acoes, placeholder_text="ID da OS", width=100)
        self.entry_id_acao.pack(side="left", padx=10, pady=10)

        self.btn_finalizar = ctk.CTkButton(self.frame_acoes, text="FINALIZAR OS", fg_color="blue", command=self.finalizar)
        self.btn_finalizar.pack(side="left", padx=10)

        self.btn_del = ctk.CTkButton(self.frame_acoes, text="APAGAR OS", fg_color="red", command=self.apagar)
        self.btn_del.pack(side="left", padx=10)

        self.btn_exportar = ctk.CTkButton(self, text="EXPORTAR PARA EXCEL", fg_color="orange", text_color="black", command=self.exportar)
        self.btn_exportar.pack(pady=10)

        self.listar()

    def salvar(self):
        try:
            c, t, e, d = self.entry_cliente.get(), self.entry_tel.get(), self.entry_equip.get(), self.entry_def.get()
            vp = float(self.entry_v_pecas.get() or 0)
            vs = float(self.entry_v_serv.get() or 0)
            
            if c and e:
                conn = conectar()
                conn.execute('INSERT INTO ordens_servico (cliente, telefone, equipamento, defeito, valor_pecas, valor_servico) VALUES (?,?,?,?,?,?)',
                             (c, t, e, d, vp, vs))
                conn.commit()
                conn.close()
                messagebox.showinfo("Sucesso", "OS Aberta com sucesso!")
                self.listar()
                self.limpar_campos()
            else: messagebox.showwarning("Atenção", "Preencha Cliente e Equipamento!")
        except ValueError: 
            messagebox.showerror("Erro", "Valores de custo/serviço devem ser números.")

    def listar(self):
        self.txt_lista.delete("1.0", "end")
        self.txt_lista.insert("end", f"{'ID':<5} | {'STATUS':<12} | {'CLIENTE':<20} | {'EQUIPAMENTO':<20} | {'LUCRO':<10}\n")
        self.txt_lista.insert("end", "-"*90 + "\n")
        
        conn = conectar()
        cursor = conn.execute('SELECT id, status, cliente, equipamento, valor_servico - valor_pecas FROM ordens_servico')
        for l in cursor.fetchall():
            self.txt_lista.insert("end", f"{l[0]:<5} | {l[1]:<12} | {l[2]:<20} | {l[3]:<20} | R${l[4]:>8.2f}\n")
        conn.close()

    def finalizar(self):
        id_os = self.entry_id_acao.get()
        if id_os:
            conn = conectar()
            cursor = conn.execute('UPDATE ordens_servico SET status="Finalizado" WHERE id=?', (id_os,))
            if cursor.rowcount > 0:
                conn.commit()
                messagebox.showinfo("Sucesso", f"OS {id_os} finalizada!")
                self.listar()
            else:
                messagebox.showwarning("Erro", "ID não encontrado.")
            conn.close()
            self.entry_id_acao.delete(0, 'end')

    def apagar(self):
        id_os = self.entry_id_acao.get()
        if id_os:
            if messagebox.askyesno("Confirmar", f"Deseja realmente apagar a OS {id_os}?"):
                conn = conectar()
                conn.execute('DELETE FROM ordens_servico WHERE id=?', (id_os,))
                conn.commit()
                conn.close()
                self.listar()
                self.entry_id_acao.delete(0, 'end')

    def limpar_campos(self):
        self.entry_cliente.delete(0, 'end')
        self.entry_tel.delete(0, 'end')
        self.entry_equip.delete(0, 'end')
        self.entry_v_pecas.delete(0, 'end')
        self.entry_v_serv.delete(0, 'end')
        self.entry_def.delete(0, 'end')

    def exportar(self):
        conn = conectar()
        cursor = conn.execute('SELECT * FROM ordens_servico')
        with open('gestao_oficina.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['ID','Cliente','Telefone','Equipamento','Defeito','Status','Custo Peças','Valor Serviço'])
            writer.writerows(cursor.fetchall())
        messagebox.showinfo("Exportação", "Relatório CSV gerado!")

if __name__ == "__main__":
    criar_tabela()
    App().mainloop()