import pandas as pd
import random
import os

# --- CONFIGURACION GENERAL ---
OUTPUT_FILE = os.path.join('data', 'raw', 'DB_amazon_multilingual_v6.csv')
NUM_ROWS = 25000  # Aumentamos a 25k para mayor densidad de datos

# --- BANCO DE COMPONENTES (BUILDING BLOCKS) ---

# EMOTICONOS (Contexto emocional)
happy_emojis = [":-)", ":)", ":D", "xD", "<3", ";)", "(:"]
sad_emojis = [":(", ":-(", ":/", ":'(", "D:", ">:(", ":-((", ">:O"]
neu_emojis = [":/", ":|", "-_-", ":S", "Hmm"]  # NUEVO: Emojis neutros

# ==================== ESPAÑOL (ES) ====================

# 1. BLOQUES PARA RESEÑAS ESTANDAR (Tu codigo original)
es_pos_intros = [
    "Acaba de llegar y mi primera impresión es excelente.", "Después de investigar mucho, me decidí por este modelo.",
    "Llevo usándolo una semana y estoy encantado.", "Buscaba algo duradero y creo que acerté.",
    "Es exactamente lo que necesitaba para mi trabajo.", "El paquete llegó antes de lo esperado y bien protegido.",
    "Tenía dudas al principio, pero valió la pena.", "Es un producto fantástico por el precio que tiene."
]
es_pos_body = [
    "La calidad de construcción se siente muy premium y sólida.", "No es el más barato, pero la calidad lo justifica totalmente.",
    "Los materiales son agradables al tacto y se ven resistentes.", "Funciona de maravilla, mucho mejor que mi anterior modelo.",
    "El diseño es elegante y combina perfecto con mi decoración.", "Es muy fácil de configurar, en minutos estaba listo.",
    "Cumple perfectamente con lo prometido en la descripción.", "La batería dura muchísimo más de lo que esperaba.",
    "Los botones responden bien y el ajuste es perfecto.", "Me sorprende lo bien hecho que está cada detalle."
]
es_pos_outro = [
    "Sin duda una compra maestra. Lo recomiendo.", "Creo que fue la elección correcta. Muy satisfecho.",
    "No creo que te equivoques con este producto.", "Definitivamente volvería a comprarlo.",
    "Relación calidad-precio insuperable. 5 estrellas.", "Una maravilla. Super recomendado.",
    "Si estás dudando, cómpralo. No te arrepentirás."
]

es_neg_intros = [
    "Tenía altas expectativas, pero estoy decepcionado.", "Lamentablemente, no puedo recomendar esto.",
    "El producto llegó tarde y en mal estado.", "Después de dos días de uso, dejó de funcionar.",
    "No se parece en nada a las fotos de la descripción.", "Es la peor compra que he hecho en mucho tiempo.",
    "Ahorra tu dinero y busca otra opción."
]
es_neg_body = [
    "La calidad es pésima, parece un juguete barato.", "Se siente frágil y mal construido.",
    "Intenté contactar a soporte y nadie responde.", "No funciona como debería, tiene muchos fallos.",
    "Es demasiado caro para la poca calidad que ofrece.", "Las instrucciones son confusas y faltan piezas.",
    "El material se raya con solo mirarlo.", "Hace un ruido extraño y se calienta mucho.",
    "Prometían durabilidad, pero se rompió enseguida."
]
es_neg_outro = [
    "Voy a solicitar la devolución inmediatamente.", "Una estafa total. No lo compren.",
    "Muy mala experiencia. Eviten este producto.", "Dinero tirado a la basura.",
    "Le daría cero estrellas si pudiera.", "Totalmente inaceptable."
]

es_neu_intros = [
    "El producto está bien, pero no es nada del otro mundo.", "Tengo sentimientos encontrados con esta compra.",
    "Llegó a tiempo, pero esperaba algo mejor.", "Es una opción decente si no quieres gastar mucho.",
    "Cumple su función, sin destacar demasiado."
]
es_neu_body = [
    "La calidad es aceptable por el precio, pero tiene detalles.", "Funciona, aunque a veces es un poco lento.",
    "No es malo, pero tampoco es excelente.", "El diseño es bonito, pero los materiales se sienten simples.",
    "Sirve para lo básico, no le pidas mucho más.", "Está bien para un uso ocasional.",
    "Lo uso a diario y aguanta, aunque ya se nota desgaste."
]
es_neu_outro = [
    "Es un producto promedio. 3 estrellas.", "No está mal, pero hay opciones mejores.",
    "Por el precio, supongo que está bien.", "Me lo quedo, pero no lo volvería a comprar.",
    "Aceptable, sin más."
]

# 2. BLOQUES MATIZADOS POSITIVOS (Positivo pero...)
es_nuance_start = [
    "La calidad es realmente buena,", "El producto se siente premium,", "Me encanta el diseño,",
    "Funciona de maravilla,", "Es justo lo que buscaba,", "Estoy muy contento con la compra,"
]
es_connector_adversative = ["pero", "aunque", "sin embargo", "lo único malo es que", "excepto que"]
es_nuance_gripe = [
    "el envío tardó un poco", "la caja llegó algo golpeada", "el color es más claro que en la foto",
    "las instrucciones son breves", "el cable es algo corto", "vino con poco empaque"
]
es_connector_resolution = [". Aún así,", ". Dejando eso de lado,", ". Fuera de esos detalles,", ". A pesar de eso,"]

# 3. BLOQUES NEGATIVOS COMPARATIVOS (Nostalgia -> Decepción)
es_comp_neg_past = [
    "Tuve la versión anterior de este producto y era increíble.", "Solía ser fanático de esta marca por su calidad.", 
    "Compré esto esperando que fuera igual al modelo viejo.", "Tenía el modelo original y me duró años.",
    "Pensé que recibiría la misma calidad de siempre."
]
es_comp_neg_reality = [
    "sin embargo, este nuevo modelo es un desastre.", "pero han bajado muchísimo la calidad.",
    "pero nada que ver, es puro plástico barato.", "lamentablemente, han arruinado el diseño.",
    "pero esta versión es una decepción total."
]
es_comp_neg_flaw = [
    "El material ahora resbala y se siente inseguro.", "Le quitaron funciones clave que el otro tenía.",
    "Ya no trae los accesorios que venían antes.", "Se siente mucho más frágil y ligero (en el mal sentido).",
    "El ajuste es peor y se sale todo el tiempo."
]
es_comp_neg_outro = [
    "No lo compren, busquen la versión antigua.", "Una pena cómo arruinaron un buen producto.",
    "Definitivamente no vale lo que cuesta ahora.", "Devolución inmediata, no es lo que era.",
    "Le doy 1 estrella por engañar al cliente."
]

# 4. NEUTROS DETALLADOS (NUEVO: Color, Fit, Calidad Mixta)
es_neu_det_start = [
    "Uso esta marca desde hace años, así que compré uno de inmediato.", "Pedí dos de estos para mi esposa y para mí.",
    "La protección parece buena, dicho sea de paso.", "El producto se ve bien, pero la caja venía abierta.",
    "He usado este mismo modelo en todos mis teléfonos."
]
es_neu_det_gripe = [
    "Tristemente, es muy bultoso e incómodo de sostener.", "El color verde es en realidad azul turquesa, nada que ver con la foto.",
    "Los lados quedan flojos y entra polvo fácilmente.", "La calidad ha cambiado, ahora es más delgado y se siente barato.",
    "No cubre bien los lentes de la cámara, hay un hueco grande."
]
es_neu_det_resolution = [
    "Siento que tengo menos agarre con esta funda.", "Tuve que quedármelo porque necesitaba protección urgente.",
    "Confío en la marca, pero las fotos son engañosas.", "Estoy nervioso de que se me caiga porque ya no protege igual.",
    "Espero que aguante, pero no estoy 100% seguro."
]
es_neu_det_outro = [
    "Le doy 3 estrellas por eso.", "Me lo quedo, pero no estoy encantado.",
    "Funciona a corto plazo, pero buscaré otro.", "Decepcionado por la falta de ajuste.",
    "Es mediocre para el precio que tiene."
]

# ==================== INGLES (EN) ====================

# 1. STANDARD BLOCKS
en_pos_intros = [
    "Just arrived, so cannot comment on longevity yet, but first impressions are great.", "Much research led me to choose this one over the others.",
    "I believe it was the right choice after reading many reviews.", "It is not the cheapest, but it seems to hit the sweet spot.",
    "I have been using this for a month and I am impressed.", "Arrived quickly and packaging was secure."
]
en_pos_body = [
    "It appears to be very well made and should prove to be durable.", "Raised edges provide the protection I want without the weight.",
    "Color is a perfect match for my device.", "Buttons and controls all work as they should.",
    "It fits tightly and feels very premium in hand.", "The build quality exceeds my expectations for this price point.",
    "Installation was a breeze, very user friendly.", "Performance is top-notch, handles everything I throw at it.",
    "The material feels sturdy and robust."
]
en_pos_outro = [
    "I don't think you can go wrong with this one.", "Highly recommended purchase.", "Five stars all the way.",
    "Excellent value for money.", "I would definitely buy this again.", "A solid product that delivers on its promises."
]

en_neg_intros = [
    "I really wanted to like this, but it failed.", "Do not waste your money on this junk.",
    "Arrived broken and customer service is non-existent.", "Very disappointed with the quality of this item.",
    "It stopped working after just a few days."
]
en_neg_body = [
    "The material feels cheap and flimsy.", "It does not fit properly, very loose.",
    "Description is misleading, does not do what it says.", "Battery life is terrible, barely lasts an hour.",
    "It overheats constantly and makes a weird noise.", "Missing parts and instructions were in another language.",
    "The design is flawed and impractical."
]
en_neg_outro = [
    "Returning it immediately.", "Total waste of time and money.", "Stay away from this brand.",
    "I regret buying this.", "Zero stars if possible."
]

en_neu_intros = [
    "It is okay, but nothing special.", "Mixed feelings about this product.", "It gets the job done, but leaves room for improvement.",
    "Decent item for the price.", "Arrived on time, but quality is just average."
]
en_neu_body = [
    "It works, but feels a bit cheap.", "Good for basic tasks, but struggles with heavy use.",
    "The color is slightly different from the picture.", "Not the best I have used, but not the worst.",
    "Battery life is average, gets me through the day.", "It is functional, just don't expect premium quality."
]
en_neu_outro = [
    "Three stars. Average performance.", "It is what it is.", "Good as a backup, but not as a main driver.",
    "Fair price for fair quality.", "I guess I will keep it for now."
]

# 2. NUANCED POSITIVE
en_nuance_start = [
    "The case is really good quality,", "I actually love this product,", "Build quality is solid,",
    "Works perfectly for my needs,", "Surprisingly good performance,"
]
en_connector_adversative = ["but", "however", "although", "the only downside is that", "except"]
en_nuance_gripe = [
    "it came in little to no packing", "shipping took a few extra days", "the color is lighter than shown",
    "it had a weird smell at first", "the manual is confusing"
]
en_connector_resolution = [". Other than those nitpicks,", ". That being said,", ". Regardless,", ". Still,"]

# 3. COMPARATIVE NEGATIVE
en_comp_neg_past = [
    "I had bought one back in the day and it was great.", "I used to swear by this brand for their durability.",
    "Buying this for my new phone, I thought I'd get something similar to the old one.", "My previous model lasted for years without issue.",
    "I expected the same premium feel as the first generation."
]
en_comp_neg_reality = [
    "well, this new version is a huge step back.", "but they completely cheaped out on materials.",
    "however, this is nothing like the original.", "unfortunately, the quality has gone downhill.",
    "but to my surprise, it feels like a knock-off."
]
en_comp_neg_flaw = [
    "There is no screen protector included anymore.", "The rubber is gone, now it's just hard slippery plastic.",
    "It slides all over the place, unlike the old rubber one.", "It doesn't fit securely and feels loose.",
    "They removed the best features it used to have."
]
en_comp_neg_outro = [
    "My other one never fell once, this one fell twice already.", "Do not buy this expecting the old quality.",
    "Very disappointed, returning it.", "One star. They ruined a great product.",
    "Not worth the money anymore."
]

# 4. DETAILED NEUTRAL (NEW)
en_neu_det_start = [
    "I've used OtterBox cases for years so I ordered one right away.", "We ordered two of these, for my wife and my phone.",
    "The case seems to offer good protection, generally.", "The box was already opened when it came in the mail.",
    "I have used this exact model for all my phones with no issues."
]
en_neu_det_gripe = [
    "Sadly, it is bulky and awkward to hold.", "The green is actually blue to aqua, not close to the picture.",
    "Sides by the control buttons are loose and floppy.", "However, the product has changed, it is thinner now.",
    "There is a large gap around the camera area."
]
en_neu_det_resolution = [
    "I feel like I have less of a grip on my phone.", "I trust the brand, but the colors are quite a bit off.",
    "Allows dust and debris to get in easily.", "I'm nervous about dropping my phone now.",
    "I had to use it because I needed a case immediately."
]
en_neu_det_outro = [
    "Giving it 3 stars because of this.", "It'll work short term, but I'm disappointed.",
    "Considering returning since I expected more.", "Quality doesn't seem to be the same anymore.",
    "It fits, but leaves a lot to be desired."
]

# ==================== PORTUGUES (PT) ====================

# 1. BLOCOS PADRAO
pt_pos_intros = [
    "Acabou de chegar e a primeira impressão é excelente.", "Depois de pesquisar muito, decidi por este modelo.",
    "Estou usando há uma semana e estou adorando.", "Chegou antes do prazo e muito bem embalado.", "Acredito que fiz a escolha certa."
]
pt_pos_body = [
    "A qualidade de construção é muito robusta e premium.", "Não é o mais barato, mas vale cada centavo.",
    "Funciona perfeitamente, muito rápido e eficiente.", "O design é lindo e combina com tudo.",
    "Encaixa perfeitamente e os botões respondem bem.", "Superou minhas expectativas em todos os sentidos.",
    "A bateria dura muito, estou impressionado.", "Material muito agradável ao toque."
]
pt_pos_outro = [
    "Recomendo fortemente a compra.", "Nota 10. Excelente produto.", "Compraria novamente sem dúvidas.",
    "Melhor custo-benefício do mercado.", "Uma maravilha, podem comprar sem medo."
]

pt_neg_intros = [
    "Estou muito decepcionado com a compra.", "O produto chegou com defeito.", "Não recomendo de jeito nenhum.",
    "Pior dinheiro que já gastei.", "A propaganda é enganosa."
]
pt_neg_body = [
    "A qualidade é péssima, parece descartável.", "Quebrou no segundo dia de uso.", "Não funciona como prometido na descrição.",
    "O suporte não responde aos meus emails.", "Veio faltando peças e a caixa estava amassada.", "É muito frágil, não vai durar nada."
]
pt_neg_outro = [
    "Vou pedir reembolso agora mesmo.", "Fujam desse produto.", "Uma vergonha venderem isso.",
    "Não comprem, é furada.", "Experiência horrível."
]

pt_neu_intros = [
    "O produto é razoável, cumpre o que promete.", "Não é ruim, mas esperava mais.", "Chegou tudo certo, mas a qualidade é média.",
    "É uma opção barata que quebra o galho.", "Tenho sentimentos mistos sobre isso."
]
pt_neu_body = [
    "Funciona bem, mas o acabamento deixa a desejar.", "Pelo preço, não dá para exigir muito.", "A cor é um pouco diferente da foto.",
    "Serve para o básico, mas engasga em tarefas pesadas.", "É aceitável, mas existem opções melhores.", "A bateria dura pouco, mas carrega rápido."
]
pt_neu_outro = [
    "Dou 3 estrelas. É ok.", "Dá para o gasto.", "Razoável pelo valor pago.", "Não compraria de novo, mas vou usar.", "Mediano."
]

# 2. MATIZADOS POSITIVOS
pt_nuance_start = [
    "A qualidade é muito boa,", "Gostei bastante do produto,", "O acabamento é premium,", "Funciona super bem,", "Atendeu minhas expectativas,"
]
pt_connector_adversative = ["mas", "porém", "embora", "só que", "no entanto"]
pt_nuance_gripe = [
    "a entrega demorou um pouco", "a caixa veio amassada", "a cor é diferente da foto", "o manual é difícil de ler", "veio sem proteção extra"
]
pt_connector_resolution = [". Mesmo assim,", ". Tirando isso,", ". Fora esse detalhe,", ". Ainda assim,"]

# 3. COMPARATIVO NEGATIVO
pt_comp_neg_past = [
    "Eu tinha o modelo antigo e era fantástico.", "Sempre comprei essa marca pela confiança.",
    "Comprei achando que seria igual ao anterior que durou anos.", "O modelo da geração passada era perfeito.",
    "Esperava a mesma qualidade de sempre."
]
pt_comp_neg_reality = [
    "mas essa nova versão é horrível.", "porém, a qualidade caiu drasticamente.",
    "só que esse aqui parece de brinquedo.", "mas infelizmente mudaram os materiais.",
    "no entanto, foi uma grande decepção."
]
pt_comp_neg_flaw = [
    "Agora é feito de um plástico duro que escorrega.", "Tiraram a proteção de borracha que era ótima.",
    "O antigo nunca caía, esse desliza da mesa toda hora.", "Não protege nada comparado ao velho.",
    "O acabamento ficou muito inferior."
]
pt_comp_neg_outro = [
    "Não comprem achando que é o mesmo.", "Estragaram um produto que era bom.",
    "Dinheiro jogado fora, vou devolver.", "Uma estrela pela falta de respeito com o consumidor.",
    "Jamais comprarei novamente."
]

# 4. NEUTROS DETALLADOS (NOVO)
pt_neu_det_start = [
    "Uso capas dessa marca há anos, então comprei logo.", "Encomendei duas dessas para mim e minha esposa.",
    "Parece oferecer boa proteção no geral.", "A caixa já estava aberta quando chegou.",
    "Sempre usei este modelo exato em meus celulares."
]
pt_neu_det_gripe = [
    "Infelizmente, é muito volumoso e estranho de segurar.", "O verde na verdade é azul turquesa, nada a ver com a foto.",
    "As laterais perto dos botões são frouxas.", "No entanto, o produto mudou, agora é mais fino.",
    "Há um grande espaço ao redor da câmera."
]
pt_neu_det_resolution = [
    "Sinto que tenho menos firmeza ao segurar o celular.", "Confio na marca, mas as cores estão bem erradas.",
    "Deixa entrar poeira e sujeira facilmente.", "Estou com medo de deixar cair porque não protege igual.",
    "Tive que usar porque precisava de uma capa urgente."
]
pt_neu_det_outro = [
    "Dou 3 estrelas por isso.", "Vou ficar com ela, mas estou decepcionado.",
    "Vou devolver pois esperava mais.", "A qualidade não parece ser mais a mesma.",
    "Encaixa, mas deixa muito a desejar."
]

# --- LOGICA DE GENERACION ---

def generate_standard_review(lang, sentiment):
    """Genera una reseña estandar uniendo Intro + Cuerpo + Conclusion"""
    if lang == 'es':
        pool = (es_pos_intros, es_pos_body, es_pos_outro) if sentiment == 'Positivo' else \
               (es_neg_intros, es_neg_body, es_neg_outro) if sentiment == 'Negativo' else \
               (es_neu_intros, es_neu_body, es_neu_outro)
    elif lang == 'en':
        pool = (en_pos_intros, en_pos_body, en_pos_outro) if sentiment == 'Positivo' else \
               (en_neg_intros, en_neg_body, en_neg_outro) if sentiment == 'Negativo' else \
               (en_neu_intros, en_neu_body, en_neu_outro)
    elif lang == 'pt':
        pool = (pt_pos_intros, pt_pos_body, pt_pos_outro) if sentiment == 'Positivo' else \
               (pt_neg_intros, pt_neg_body, pt_neg_outro) if sentiment == 'Negativo' else \
               (pt_neu_intros, pt_neu_body, pt_neu_outro)

    intros, bodies, outros = pool
    parts = [random.choice(intros)]
    parts.extend(random.sample(bodies, random.randint(1, 2)))
    parts.append(random.choice(outros))
    return " ".join(parts)

def generate_nuanced_positive(lang):
    """Genera una reseña compleja: Empieza bien -> Queja menor -> Termina bien (Positivo)"""
    if lang == 'es': parts = [es_nuance_start, es_connector_adversative, es_nuance_gripe, es_connector_resolution, es_pos_outro]
    elif lang == 'en': parts = [en_nuance_start, en_connector_adversative, en_nuance_gripe, en_connector_resolution, en_pos_outro]
    elif lang == 'pt': parts = [pt_nuance_start, pt_connector_adversative, pt_nuance_gripe, pt_connector_resolution, pt_pos_outro]
    
    text = f"{random.choice(parts[0])} {random.choice(parts[1])} {random.choice(parts[2])}{random.choice(parts[3])} {random.choice(parts[4])}"
    if random.random() < 0.3: text += " " + random.choice(happy_emojis)
    return text

def generate_comparative_negative(lang):
    """Genera una reseña comparativa: Empieza bien (Pasado) -> Termina mal (Presente) (Negativo)"""
    if lang == 'es': parts = [es_comp_neg_past, es_comp_neg_reality, es_comp_neg_flaw, es_comp_neg_outro]
    elif lang == 'en': parts = [en_comp_neg_past, en_comp_neg_reality, en_comp_neg_flaw, en_comp_neg_outro]
    elif lang == 'pt': parts = [pt_comp_neg_past, pt_comp_neg_reality, pt_comp_neg_flaw, pt_comp_neg_outro]
    
    text = f"{random.choice(parts[0])} {random.choice(parts[1])} {random.choice(parts[2])} {random.choice(parts[3])}"
    if random.random() < 0.4: text += " " + random.choice(sad_emojis)
    return text

def generate_detailed_neutral(lang):
    """Genera reseñas neutras complejas (NUEVO: Color mal, Calidad bajo, Fit raro)"""
    if lang == 'es': parts = [es_neu_det_start, es_neu_det_gripe, es_neu_det_resolution, es_neu_det_outro]
    elif lang == 'en': parts = [en_neu_det_start, en_neu_det_gripe, en_neu_det_resolution, en_neu_det_outro]
    elif lang == 'pt': parts = [pt_neu_det_start, pt_neu_det_gripe, pt_neu_det_resolution, pt_neu_det_outro]
    
    text = f"{random.choice(parts[0])} {random.choice(parts[1])} {random.choice(parts[2])} {random.choice(parts[3])}"
    if random.random() < 0.3: text += " " + random.choice(neu_emojis)
    return text

def main():
    print(f"[INFO] Generando {NUM_ROWS} reseñas V6 (Incluyendo NEUTROS COMPLEJOS)...")
    
    data = []
    langs = ['es', 'en', 'pt']
    
    for _ in range(NUM_ROWS):
        lang = random.choice(langs)
        rand_val = random.random()
        
        # DISTRIBUCION ESTRATEGICA V6
        # 20% Positivos Complejos
        # 20% Negativos Comparativos
        # 20% Neutros Detallados (NUEVO - Solucion caso 3 estrellas)
        # 15% Positivo Estandar
        # 15% Negativo Estandar
        # 10% Neutro Estandar
        
        if rand_val < 0.20:
            text = generate_nuanced_positive(lang)
            sentiment = "Positivo"
        elif rand_val < 0.40:
            text = generate_comparative_negative(lang)
            sentiment = "Negativo"
        elif rand_val < 0.60:
            text = generate_detailed_neutral(lang)
            sentiment = "Neutro"
        elif rand_val < 0.75:
            text = generate_standard_review(lang, "Positivo")
            sentiment = "Positivo"
        elif rand_val < 0.90:
            text = generate_standard_review(lang, "Negativo")
            sentiment = "Negativo"
        else:
            text = generate_standard_review(lang, "Neutro")
            sentiment = "Neutro"
            
        title = " ".join(text.split()[:5]) + "..."
        data.append([text, title, sentiment])
    
    # Crear DataFrame
    df = pd.DataFrame(data, columns=['comentario', 'titulo', 'etiqueta'])
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    df.to_csv(OUTPUT_FILE, sep=';', index=False, encoding='utf-8')
    
    print(f"[EXITO] Dataset V6 generado en: {OUTPUT_FILE}")
    print(df.head())

if __name__ == "__main__":
    main()