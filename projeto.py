import ast
import operator
import tkinter as tk

# --- Paleta de cores roxa ---
COR_FUNDO = "#1b0b2e"
COR_VISOR_BG = "#2c134a"
COR_VISOR_FG = "#f5ebff"
COR_NUM_BG = "#3a1961"
COR_NUM_FG = "#ffffff"
COR_NUM_ATIVO = "#4e2382"
COR_OP_BG = "#52218a"
COR_OP_FG = "#f3e8ff"
COR_OP_ATIVO = "#6b2db3"
COR_ACAO_BG = "#3d1659"
COR_ACAO_FG = "#e9d5ff"
COR_IGUAL_BG = "#8b5cf6"
COR_IGUAL_FG = "#ffffff"
COR_IGUAL_ATIVO = "#7c3aed"

janela = tk.Tk()
janela.title("Calculadora")
janela.geometry("310x430")
janela.minsize(280, 380)
janela.configure(bg=COR_FUNDO)

expressao = ""
novo_calculo = False

# Operacoes aritmeticas permitidas na AST
operacoes = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def avaliar(no):
    if isinstance(no, ast.Constant):
        if isinstance(no.value, (int, float)) and not isinstance(no.value, bool):
            return no.value
        raise ValueError("Numero invalido")

    if isinstance(no, ast.BinOp):
        tipo = type(no.op)
        if tipo not in operacoes:
            raise ValueError("Operacao invalida")

        esquerda = avaliar(no.left)
        direita = avaliar(no.right)

        # Evita calculos de potencia excessivos que travem a interface
        if tipo is ast.Pow and abs(esquerda) > 1e9 and abs(direita) > 100:
            raise OverflowError("Potencia muito grande")

        return operacoes[tipo](esquerda, direita)

    if isinstance(no, ast.UnaryOp):
        tipo = type(no.op)
        if tipo not in operacoes:
            raise ValueError("Operacao invalida")

        return operacoes[tipo](avaliar(no.operand))

    raise ValueError("Expressao invalida")


def atualizar_visor(texto):
    visor.config(state="normal")
    visor.delete(0, tk.END)
    visor.insert(0, texto)
    visor.config(state="readonly")


def adicionar(valor):
    global expressao, novo_calculo

    if novo_calculo:
        if valor in "+-*/^":
            novo_calculo = False
        else:
            expressao = ""
        novo_calculo = False

    expressao += valor
    atualizar_visor(expressao)


def apagar():
    global expressao, novo_calculo

    if novo_calculo:
        limpar()
        return

    expressao = expressao[:-1]
    atualizar_visor(expressao)


def limpar():
    global expressao, novo_calculo

    expressao = ""
    novo_calculo = False
    atualizar_visor("")


def calcular(event=None):
    global expressao, novo_calculo

    if not expressao.strip():
        return

    # Converte '^' visual para '**' usado pelo Python/AST
    expr_python = expressao.replace("^", "**")

    try:
        arvore = ast.parse(expr_python, mode="eval")
        resultado = avaliar(arvore.body)

        if isinstance(resultado, float):
            if resultado.is_integer() and abs(resultado) < 1e15:
                resultado = int(resultado)
            else:
                resultado = round(resultado, 10)

        expressao = str(resultado)
        atualizar_visor(expressao)
        novo_calculo = True

    except (SyntaxError, ValueError, TypeError, ZeroDivisionError, OverflowError):
        atualizar_visor("Erro")
        expressao = ""
        novo_calculo = True


def lidar_teclado(event):
    char = event.char
    keysym = event.keysym

    if char in "0123456789+-*/^().":
        adicionar(char)
    elif keysym in ("Return", "KP_Enter", "equal"):
        calcular()
    elif keysym == "BackSpace":
        apagar()
    elif keysym == "Escape":
        limpar()


# --- Visor ---
frame_visor = tk.Frame(janela, bg=COR_FUNDO, padx=10, pady=10)
frame_visor.grid(row=0, column=0, columnspan=4, sticky="nsew")

visor = tk.Entry(
    frame_visor,
    font=("Segoe UI", 22, "bold"),
    justify="right",
    bg=COR_VISOR_BG,
    fg=COR_VISOR_FG,
    readonlybackground=COR_VISOR_BG,
    bd=0,
    highlightthickness=2,
    highlightbackground="#6d28d9",
    highlightcolor="#a855f7",
    state="readonly",
)
visor.pack(fill="both", expand=True, ipady=10, padx=2)

# --- Grade de botoes ---
# (rotulo_exibido, valor_inserido_ou_acao, estilo)
botoes = [
    ("C", "C", "acao"),
    ("(", "(", "acao"),
    (")", ")", "acao"),
    ("⌫", "⌫", "acao"),
    ("7", "7", "num"),
    ("8", "8", "num"),
    ("9", "9", "num"),
    ("/", "/", "op"),
    ("4", "4", "num"),
    ("5", "5", "num"),
    ("6", "6", "num"),
    ("*", "*", "op"),
    ("1", "1", "num"),
    ("2", "2", "num"),
    ("3", "3", "num"),
    ("-", "-", "op"),
    ("^", "^", "op"),
    ("0", "0", "num"),
    (".", ".", "num"),
    ("+", "+", "op"),
    ("=", "=", "igual"),
]

frame_botoes = tk.Frame(janela, bg=COR_FUNDO, padx=8, pady=4)
frame_botoes.grid(row=1, column=0, columnspan=4, sticky="nsew")

for idx, (texto, acao, estilo) in enumerate(botoes):
    if acao == "=":
        comando = calcular
    elif acao == "C":
        comando = limpar
    elif acao == "⌫":
        comando = apagar
    else:
        comando = lambda v=acao: adicionar(v)

    if estilo == "igual":
        bg, fg, active_bg = COR_IGUAL_BG, COR_IGUAL_FG, COR_IGUAL_ATIVO
    elif estilo == "op":
        bg, fg, active_bg = COR_OP_BG, COR_OP_FG, COR_OP_ATIVO
    elif estilo == "acao":
        bg, fg, active_bg = COR_ACAO_BG, COR_ACAO_FG, COR_OP_ATIVO
    else:
        bg, fg, active_bg = COR_NUM_BG, COR_NUM_FG, COR_NUM_ATIVO

    btn = tk.Button(
        frame_botoes,
        text=texto,
        font=("Segoe UI", 15, "bold"),
        command=comando,
        bg=bg,
        fg=fg,
        activebackground=active_bg,
        activeforeground="#ffffff",
        bd=0,
        relief="flat",
        cursor="hand2",
    )

    if texto == "=":
        # Ocupa toda a linha inferior (4 colunas)
        btn.grid(row=5, column=0, columnspan=4, sticky="nsew", padx=4, pady=4)
    else:
        linha = idx // 4
        coluna = idx % 4
        btn.grid(row=linha, column=coluna, sticky="nsew", padx=4, pady=4)

# --- Configuracao responsiva ---
janela.grid_columnconfigure(0, weight=1)
janela.grid_rowconfigure(0, weight=0)
janela.grid_rowconfigure(1, weight=1)

for col in range(4):
    frame_botoes.grid_columnconfigure(col, weight=1)

for row in range(6):
    frame_botoes.grid_rowconfigure(row, weight=1)

janela.bind("<Key>", lidar_teclado)
janela.mainloop()
