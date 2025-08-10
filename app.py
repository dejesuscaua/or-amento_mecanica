from flask import Flask, render_template, request, send_file
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
import io

app = Flask(__name__)

def gerar_orcamento_pdf(dados):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    largura, altura = A4

    # Fundo cinza claro para cabeçalho
    pdf.setFillColorRGB(0.9, 0.9, 0.9)
    pdf.rect(0, altura - 30*mm, largura, 30*mm, fill=1, stroke=0)
    pdf.setFillColorRGB(0, 0, 0)

    # Nome empresa - centralizado no cabeçalho
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawCentredString(largura / 2, altura - 20*mm, dados.get("empresa_nome", ""))
    pdf.setFont("Helvetica", 10)
    pdf.drawCentredString(largura / 2, altura - 26*mm, dados.get("empresa_dados", ""))

    quadrado_y = altura - 45*mm
    quadrado_tamanho = 6*mm
    espaco_texto = 3*mm  # espaço entre quadrado e texto

    # Avaliação
    avaliacao_x = 15*mm
    pdf.rect(avaliacao_x, quadrado_y, quadrado_tamanho, quadrado_tamanho)
    pdf.drawString(avaliacao_x + quadrado_tamanho + espaco_texto, quadrado_y + quadrado_tamanho/2 - 4, "AVALIAÇÃO")

    # Ordem de Serviço
    ordem_x = 65*mm  # ajuste para espaçamento horizontal
    pdf.rect(ordem_x, quadrado_y, quadrado_tamanho, quadrado_tamanho)
    pdf.drawString(ordem_x + quadrado_tamanho + espaco_texto, quadrado_y + quadrado_tamanho/2 - 4, "ORDEM DE SERVIÇO")


    # Caixa do cliente à esquerda (fundo leve)
    cliente_box_x = 15*mm
    cliente_box_y = altura - 100*mm
    cliente_box_w = 85*mm
    cliente_box_h = 50*mm
    pdf.setFillColorRGB(0.95, 0.95, 0.95)
    pdf.rect(cliente_box_x, cliente_box_y, cliente_box_w, cliente_box_h, fill=1, stroke=0)
    pdf.setFillColorRGB(0, 0, 0)

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(cliente_box_x + 4*mm, cliente_box_y + cliente_box_h - 10*mm, "Cliente")
    pdf.setFont("Helvetica", 10)
    linha_y = cliente_box_y + cliente_box_h - 18*mm
    espacamento = 6*mm

    pdf.drawString(cliente_box_x + 4*mm, linha_y, f"Nome: {dados.get('cliente_nome','')}")
    linha_y -= espacamento
    pdf.drawString(cliente_box_x + 4*mm, linha_y, f"Telefone: {dados.get('telefone','')}")
    linha_y -= espacamento
    pdf.drawString(cliente_box_x + 4*mm, linha_y, f"Endereço: {dados.get('endereco','')}")
    linha_y -= espacamento
    pdf.drawString(cliente_box_x + 4*mm, linha_y, f"Nº: {dados.get('numero','')}")

    # Dados veículo na parte superior direita
    veiculo_x = cliente_box_x + cliente_box_w + 10*mm
    veiculo_y = altura - 55*mm
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(veiculo_x, veiculo_y, "Veículo")
    pdf.setFont("Helvetica", 10)
    linha_y = veiculo_y - 8*mm
    pdf.drawString(veiculo_x, linha_y, f"Marca: {dados.get('marca','')}")
    linha_y -= espacamento
    pdf.drawString(veiculo_x, linha_y, f"Modelo: {dados.get('modelo','')}")
    linha_y -= espacamento
    pdf.drawString(veiculo_x, linha_y, f"Placa: {dados.get('placa','')}")
    linha_y -= espacamento
    pdf.drawString(veiculo_x, linha_y, f"Ano: {dados.get('ano','')}")
    linha_y -= espacamento
    pdf.drawString(veiculo_x, linha_y, f"Cor: {dados.get('cor','')}")
    linha_y -= espacamento
    pdf.drawString(veiculo_x, linha_y, f"Km: {dados.get('km','')}")

    # Hora, entrada e entrega (abaixo veículo)
    linha_y -= espacamento * 1.5
    pdf.drawString(veiculo_x, linha_y, f"Hora: {dados.get('hora','')}")
    linha_y -= espacamento
    pdf.drawString(veiculo_x, linha_y, f"Entrada: {dados.get('entrada','')}")
    linha_y -= espacamento
    pdf.drawString(veiculo_x, linha_y, f"Entrega: {dados.get('entrega','')}")

    # Linha separadora
    y = cliente_box_y - 25*mm
    pdf.line(15*mm, y, largura - 15*mm, y)

    # Cabeçalho da tabela
    y -= 10*mm
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(15*mm, y, "Serviço / Peça")
    pdf.drawString(150*mm, y, "Preço (R$)")
    pdf.line(15*mm, y - 2, largura - 15*mm, y - 2)
    pdf.setFont("Helvetica", 10)

    # Lista de serviços
    y -= 8*mm
    total_servicos = 0
    descricoes = dados.get("descricao", [])
    valores = dados.get("valor_unitario", [])

    for servico, preco_str in zip(descricoes, valores):
        if servico.strip() and preco_str.strip():
            try:
                preco = float(preco_str.replace(',', '.'))
            except:
                preco = 0.0
            pdf.drawString(15*mm, y, servico)
            pdf.drawRightString(largura - 15*mm, y, f"{preco:.2f}")
            total_servicos += preco
            y -= 7*mm
            if y < 40*mm:
                pdf.showPage()
                y = altura - 40*mm

    # Custos extras
    serv_terc = float(dados.get("servicos_terceiros", "0") or "0")
    mat_usado = float(dados.get("material_usado", "0") or "0")
    mao_obra = float(dados.get("mao_obra", "0") or "0")

    y -= 10*mm
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(15*mm, y, "Custos Extras")
    y -= 7*mm
    pdf.setFont("Helvetica", 10)
    pdf.drawString(20*mm, y, "Serviços Terceiros:")
    pdf.drawRightString(largura - 15*mm, y, f"{serv_terc:.2f}")
    y -= 6*mm
    pdf.drawString(20*mm, y, "Material Usado:")
    pdf.drawRightString(largura - 15*mm, y, f"{mat_usado:.2f}")
    y -= 6*mm
    pdf.drawString(20*mm, y, "Mão de Obra:")
    pdf.drawRightString(largura - 15*mm, y, f"{mao_obra:.2f}")

    # Total Geral
    total_geral = total_servicos + serv_terc + mat_usado + mao_obra
    y -= 12*mm
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(15*mm, y, "TOTAL R$")
    pdf.drawRightString(largura - 15*mm, y, f"{total_geral:.2f}")

    # Posição da linha de assinatura (exemplo, 25mm acima da margem inferior)
    assinatura_y = 25*mm
    linha_comprimento = 80*mm  # comprimento da linha
    pagina_centro_x = largura / 2

    # Cor cinza leve para a linha
    pdf.setStrokeColorRGB(0.6, 0.6, 0.6)

    # Linha de assinatura centralizada horizontalmente
    pdf.setLineWidth(1)
    pdf.line(pagina_centro_x - linha_comprimento/2, assinatura_y, pagina_centro_x + linha_comprimento/2, assinatura_y)

    # Texto abaixo da linha
    pdf.setFont("Helvetica", 10)
    pdf.setFillColorRGB(0, 0, 0)
    pdf.drawCentredString(pagina_centro_x, assinatura_y - 10, "Assinatura do Veículo")


    # Rodapé com observações (se quiser, pode incluir)

    pdf.save()
    buffer.seek(0)
    return buffer


@app.route("/")
def form():
    return render_template("form.html")

@app.route("/gerar_pdf", methods=["POST"])
def gerar_pdf():
    print("FORM DATA:", request.form)  # Debug

    dados = {}

    # Receber listas
    dados["descricao"] = request.form.getlist("descricao[]")
    dados["quantidade"] = request.form.getlist("quantidade[]")  # se quiser usar no futuro
    dados["valor_unitario"] = request.form.getlist("valor_unitario[]")

    # Campos individuais usados no PDF - adicionei os que estavam faltando
    campos_singulares = [
        "empresa_nome", "empresa_dados", "cliente_nome", "telefone", "endereco", "numero",
        "marca", "modelo", "placa", "cor", "km", "ano", "hora", "entrada", "entrega",
        "servicos_terceiros", "material_usado", "mao_obra"
    ]
    for campo in campos_singulares:
        dados[campo] = request.form.get(campo, "").strip()

    # Validação básica
    if not dados["descricao"]:
        return "Erro: Nenhum item de descrição foi enviado.", 400

    pdf_buffer = gerar_orcamento_pdf(dados)
    return send_file(pdf_buffer, as_attachment=True, download_name="orcamento.pdf", mimetype="application/pdf")

if __name__ == "__main__":
    app.run(debug=True)
