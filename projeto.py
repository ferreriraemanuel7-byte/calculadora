import tkinter as tk
import ast
import operator

janela = tk.Tk()
janela.title("Calculadora")
janela.geometry("235x318")
janela.resizable(False, False)
janela.configure(bg="#610c93")

expressao = ""
novo_calculo = False


# Operacoes permitidas
operacoes = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def avaliar(no):
    if isinstance(no, ast.Constant):
        if type(no.value) in (int, float):
            return no.value
        raise ValueError("Numero invalido")

    if isinstance(no, ast.BinOp):
        tipo = type(no.op)

        if tipo not in operacoes:
            raise ValueError("Operacao invalida")

        esquerda = avaliar(no.left)
        direita = avaliar(no.right)

        return operacoes[tipo](esquerda, direita)

    if isinstance(no, ast.UnaryOp):
        tipo = type(no.op)

        if tipo not in operacoes:
            raise ValueError("Operacao invalida")

        return operacoes[tipo](avaliar(no.operand))

    raise ValueError("Expressao invalida")


def adicionar(valor):
    global expressao, novo_calculo

    if novo_calculo:
        if valor in "+-*/":
            novo_calculo = False
        else:
            expressao = ""

        novo_calculo = False

    expressao += valor
    visor.delete(0, tk.END)
    visor.insert(0, expressao)


def calcular():
    global expressao, novo_calculo

    try:
        arvore = ast.parse(expressao, mode="eval")
        resultado = avaliar(arvore.body)

        if isinstance(resultado, float) and resultado.is_integer():
            resultado = int(resultado)

        expressao = str(resultado)
        visor.delete(0, tk.END)
        visor.insert(0, expressao)
        novo_calculo = True

    except (SyntaxError, ValueError, TypeError,
            ZeroDivisionError, OverflowError):
        visor.delete(0, tk.END)
        visor.insert(0, "Erro")
        expressao = ""
        novo_calculo = True


def limpar():
    global expressao, novo_calculo

    expressao = ""
    novo_calculo = False
    visor.delete(0, tk.END)


visor = tk.Entry(
    janela,
    font=("Arial", 18),
    justify="right"
)
visor.grid(
    row=0,
    column=0,
    columnspan=4,
    sticky="nsew",
    padx=5,
    pady=5
)

botoes = [
    "7", "8", "9", "/",
    "4", "5", "6", "*",
    "1", "2", "3", "-",
    "0", "C", "=", "+",
]

for i, texto in enumerate(botoes):
    if texto == "=":
        comando = calcular
    elif texto == "C":
        comando = limpar
    else:
        comando = lambda v=texto: adicionar(v)

    tk.Button(
        janela,
        text=texto,
        font=("Arial", 16),
        command=comando,
        bg="#333",
        fg="white",
        bd=1
    ).grid(
        row=i // 4 + 1,
        column=i % 4,
        sticky="nsew",
        padx=2,
        pady=2
    )

for coluna in range(4):
    janela.grid_columnconfigure(coluna, weight=1)

for linha in range(1, 5):
    janela.grid_rowconfigure(linha, weight=1)

janela.grid_rowconfigure(0, weight=0)

janela.mainloop()