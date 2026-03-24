import os

PASTA_DADOS = "dados_auroque"
if not os.path.exists(PASTA_DADOS):
    os.makedirs(PASTA_DADOS)

ARQUIVO_COTAS = os.path.join(PASTA_DADOS, "base_fundos_auroque.csv")
ARQUIVO_CADASTRO = os.path.join(PASTA_DADOS, "cadastro_fundos_auroque.csv")

# Lista Mestra Completa (Antigos + 12 Novos)
LISTA_MESTRA = {
    "55577828000107": "Fundo 24 Horas FIRF RL",
    "52282978000197": "Drys Shelter FIC FIF RF CP LP RL",
    "10347493000194": "Tivio Banks RF CP FIF RL",
    "57832914000136": "A1 CP High Grade FIF CIC RF CP RL",
    "34109809000178": "Bradesco Zupo FIC FIRF LP CP",
    "53678015000170": "Vinland Crédito 10 FIC FIRF",
    "42774627000140": "V8 Cash Platinum FIF",
    "29813596000120": "XP Crédito Estruturado 15 FIC de FIF RF CP LP RL",
    "36318479000156": "Compass Yield 30 FIF RF CP LP RL",
    "28767162000179": "JGP Crédito Advisory FIF Multimercado CP RL",
    "34370777000160": "AZ Quest Altro Advisory FIC de FIF Multimercado CP",
    "39487617000119": "Legacy Capital Credit Advisory FIC FIM CP",
    "04621721000170": "XP Corporate Top CP FIF FIRF LP RL",
    "51112363000150": "Absolute Hidra IPCA FIC de FIF RF Infra CP",
    "39959025000152": "Sparta Debêntures Incentivadas Inflação FIC",
    "55994151000102": "XP IMAB5 Debêntures Incentivadas RL",
    "59657690000107": "Valora Vanguard FIC de FIDC RL",
    "58893662000118": "Jive BossaNova 90 FIDC",
    "55318040000178": "Solis Capital Antares Pioneiro FIC FIDC",
    "61020441000140": "Tivio Alt 90 FIDC RL",
    "54851094000131": "Verde AM Ipê FIDC RL",
    "10320188000109": "AZ Quest Low Vol FIF Multimercado",
    "18860059000115": "Absolute Hedge FIC de FIF Multimercado RL",
    "27928186000108": "Quantitas FIM Galápagos",
    "22918359000185": "Quantitas FIC FIM Mallorca",
    "36017731000197": "Genoa Capital Radar Advisory FIF",
    "28947266000165": "Absolute Vertex Advisory FIC FIF Multi",
    "30566221000192": "Legacy Capital Advisory FIC FIM RL",
    "39354762000121": "V8 Speedway Long Short FIF Multimercado",
    "28911549000157": "Real Investor FIC de FIF Multimercado RL",
    "10500884000105": "Real Investor FIC de FIF em Ações RL",
    "08830947000131": "Guepardo Institucional FIF em Cotas FIA RL",
    "34430477000129": "Brasil Capital 30 Advisory FIF FIA RL",
    "12082452000149": "IP Participações IPG FIC FIF Ações RL",
    "35471498000155": "Trígono Flagship 60 Small Caps FIC FIA",
    "42922205000174": "Tarpon GT 90 FIF FIA",
    "11392165000172": "AZ Quest Small Mid Caps FIC FIA",
    # NOVOS FUNDOS ABAIXO:
    "14171578000115": "Ouro Preto FIC de FIDC",
    "50367933000190": "Capitania Yield 120 FIC FIDC",
    "58038938000180": "Tivio Alt Credito High Yield 180 FIDC RL",
    "49983891000132": "Pátria Crédito Estruturado 365 FIC FIM CP",
    "36352498000107": "AZ Quest Supra FIC FIF Multimercado CP",
    "22003930000131": "XP Crédito Estruturado 120 FIC de FIF Multimercado CP RL",
    "27227796000176": "XP Crédito Estruturado 360 FIDC RL",
    "57339074000174": "Vista Macro Absoluto FI Financeiro em Cotas de FIM",
    "40796008000120": "IP Value Hedge Advisory FIC de FIF Multimercado RL",
    "32892827000143": "Absolute Pace Long Biased Advisory FIC FIA",
    "26362460000153": "Reach Total Return FIC FIA",
    "39317019000100": "Genoa Capital Arpa Advisory FIF"
}

CNPJS_LISTA = list(LISTA_MESTRA.keys())