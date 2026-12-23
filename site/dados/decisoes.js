window.DECISOES = {
 "gerado_em": "2026-12-23",
 "numeros": {
  "melhor": 29,
  "melhor_lugar": "Antônio Pereira",
  "pior": 53,
  "pior_lugar": "Kyoto",
  "perguntas": 198,
  "elos": 5,
  "moldes": 38,
  "checagens": 19,
  "cobertura": [
   {
    "pct": 29,
    "lugar": "Antônio Pereira"
   },
   {
    "pct": 30,
    "lugar": "Ouro Preto, MG"
   },
   {
    "pct": 31,
    "lugar": "Mariana, MG"
   },
   {
    "pct": 32,
    "lugar": "Catas Altas (sede)"
   },
   {
    "pct": 32,
    "lugar": "Mariana (sede)"
   },
   {
    "pct": 33,
    "lugar": "Catas Altas, MG"
   },
   {
    "pct": 33,
    "lugar": "Sobral, CE"
   },
   {
    "pct": 35,
    "lugar": "Bagé, RS"
   },
   {
    "pct": 35,
    "lugar": "Belo Horizonte, MG"
   },
   {
    "pct": 35,
    "lugar": "Pelotas, RS"
   },
   {
    "pct": 35,
    "lugar": "Poços de Caldas, MG"
   },
   {
    "pct": 35,
    "lugar": "São Luís, MA"
   },
   {
    "pct": 36,
    "lugar": "Caruaru, PE"
   },
   {
    "pct": 36,
    "lugar": "Londrina, PR"
   },
   {
    "pct": 36,
    "lugar": "Rio Verde, GO"
   },
   {
    "pct": 36,
    "lugar": "Santa Maria, RS"
   },
   {
    "pct": 37,
    "lugar": "Brasília, DF"
   },
   {
    "pct": 38,
    "lugar": "Marabá, PA"
   },
   {
    "pct": 38,
    "lugar": "Parauapebas, PA"
   },
   {
    "pct": 38,
    "lugar": "Recife, PE"
   },
   {
    "pct": 40,
    "lugar": "Camaçari, BA"
   },
   {
    "pct": 40,
    "lugar": "Capitólio, MG"
   },
   {
    "pct": 40,
    "lugar": "Cusco"
   },
   {
    "pct": 40,
    "lugar": "Mata de São João, BA"
   },
   {
    "pct": 53,
    "lugar": "Kyoto"
   }
  ]
 },
 "grupos": [
  {
   "id": "dinheiro",
   "titulo": "Travam o dinheiro",
   "sub": "Sem estas, não há como receber — nem R$ 9,90 de uma pessoa."
  },
  {
   "id": "produto",
   "titulo": "Travam o produto funcionar",
   "sub": "Peças já construídas que não entram em operação sem uma resposta."
  },
  {
   "id": "escala",
   "titulo": "Travam a escala",
   "sub": "Funcionam para 25 lugares. Não funcionam para mil."
  },
  {
   "id": "venda",
   "titulo": "Travam uma venda específica",
   "sub": "Cada uma abre a porta de um comprador."
  },
  {
   "id": "melhora",
   "titulo": "Melhoram o que já existe",
   "sub": "Nada para se não forem decididas; o produto fica menor."
  },
  {
   "id": "novo",
   "titulo": "Abre um produto novo",
   "sub": "Fora do escopo atual, e o único caminho em que a conta fecha."
  }
 ],
 "decisoes": [
  {
   "id": 1,
   "grupo": "dinheiro",
   "doc": "pergunta 1",
   "pergunta": "Quando abre o CNPJ?",
   "trava": "Vender para pessoa física exige nota fiscal. Sem CNPJ, a ficha de R$ 9,90 existe e não pode ser vendida — nem uma vez.",
   "opcoes": [
    {
     "t": "MEI agora",
     "c": "~R$ 80/mês de DAS, abre em um dia, teto de R$ 81 mil/ano",
     "rec": true,
     "p": "É o suficiente para a ficha, a aula e um primeiro contrato pequeno de prefeitura, e destrava tudo o que está pronto."
    },
    {
     "t": "Esperar o primeiro contrato",
     "c": "zero agora; a venda só acontece depois de abrir, e isso atrasa o caixa",
     "p": "Faz sentido se a primeira receita for de prefeitura por licitação, que leva meses de qualquer forma.",
     "rec": false
    }
   ],
   "sem_decidir": "A peça paga fica no ar sem botão de pagar."
  },
  {
   "id": 12,
   "grupo": "dinheiro",
   "doc": "pergunta 12",
   "pergunta": "Quem assina a conta do Open-Meteo?",
   "trava": "É o primeiro custo fixo do projeto. O plano grátis serve enquanto somos 25 lugares; não serve para mil.",
   "opcoes": [
    {
     "t": "Depois do CNPJ, no cartão da empresa",
     "c": "nada muda até lá",
     "rec": true,
     "p": "Enquanto a API grátis aguentar, não há pressa — e amarrar a primeira assinatura ao CNPJ evita cartão pessoal em conta de projeto."
    },
    {
     "t": "Cartão pessoal agora",
     "c": "resolve hoje, mistura as contas",
     "p": "Só se algum teste precisar do plano pago antes da empresa.",
     "rec": false
    }
   ],
   "sem_decidir": "Nada quebra hoje. Quebra quando a lista de lugares crescer."
  },
  {
   "id": 9,
   "grupo": "dinheiro",
   "doc": "pergunta 9 · PARTE K.6",
   "pergunta": "Existe um piso de cobertura para cobrar?",
   "trava": "A ficha de Kyoto é 53% lacuna; a de Antônio Pereira, 29%. Vender as duas a R$ 9,90 é vender coisas diferentes pelo mesmo preço.",
   "opcoes": [
    {
     "t": "Piso de cobertura: abaixo dele, não se vende",
     "c": "menos lugares vendáveis, e a peça já recusa a venda sozinha",
     "rec": true,
     "p": "A ficha paga JÁ faz isso: em Kyoto ela diz que não há o que vender, em vez de cobrar. Falta só fixar o número do piso."
    },
    {
     "t": "Preço por cobertura",
     "c": "mais justo, e exige explicar o preço variável a cada compra",
     "p": "Difícil de comunicar numa página de R$ 9,90.",
     "rec": false
    },
    {
     "t": "Preço único, com a cobertura declarada antes da compra",
     "c": "simples; o comprador decide",
     "p": "Honesto, mas quem compra 53% de lacuna se sente lesado mesmo tendo sido avisado.",
     "rec": false
    }
   ],
   "sem_decidir": "Vendemos a mesma coisa por preços que não correspondem."
  },
  {
   "id": 5,
   "grupo": "produto",
   "doc": "pergunta 5 · PARTE R",
   "pergunta": "Quem modera a fila da wikipédia?",
   "trava": "Estão publicadas 198 perguntas abertas pedindo resposta. Fila sem moderador é feed — e feed sobre risco é o problema que o projeto nasceu para resolver.",
   "opcoes": [
    {
     "t": "Você, com volume baixo e canal por e-mail",
     "c": "zero de infraestrutura; seu tempo",
     "rec": true,
     "p": "Enquanto a contribuição for de dezenas por mês, moderar é ler e-mail. E é o único jeito de aprender o que chega antes de automatizar."
    },
    {
     "t": "Os três do time, em rodízio",
     "c": "divide o tempo; exige combinar critério",
     "p": "Melhor quando o volume crescer, e precisa de um critério escrito que hoje não existe.",
     "rec": false
    },
    {
     "t": "Só publica o que tem fonte conferível",
     "c": "modera sozinho; joga fora o relato de quem mora lá",
     "p": "Perde justamente o que a wikipédia tem de único.",
     "rec": false
    }
   ],
   "sem_decidir": "A caixa de contribuição não pode ser ligada."
  },
  {
   "id": 4,
   "grupo": "produto",
   "doc": "pergunta 4",
   "pergunta": "A IA responde quando o banco está em silêncio?",
   "trava": "Um assistente que inventa risco é pior do que nenhum. Mas um que só cala também não serve.",
   "opcoes": [
    {
     "t": "Diz o que não sabe e aponta a fonte oficial — nunca preenche",
     "c": "nenhum; é a regra que todas as peças já seguem",
     "rec": true,
     "p": "É a mesma regra da ficha, da aula e do relatório. Falta só o seu sim explícito para valer também na conversa."
    },
    {
     "t": "Responde com o que encontrar na hora",
     "c": "parece melhor e quebra a tese inteira",
     "p": "Qualquer número sem fonte vira nosso quando sai da nossa tela.",
     "rec": false
    }
   ],
   "sem_decidir": "Nenhuma camada de conversa pode ser construída."
  },
  {
   "id": 10,
   "grupo": "escala",
   "doc": "pergunta 10 · PARTE I.2",
   "pergunta": "A busca de lugar é índice nosso ou provedor pago?",
   "trava": "O Nominatim está fora (os termos dele proíbem uso assim). Hoje a lista de lugares é fixa; sem busca, ninguém procura o próprio.",
   "opcoes": [
    {
     "t": "Índice nosso, do IBGE + GeoNames",
     "c": "trabalho uma vez; zero por mês",
     "rec": true,
     "p": "Município brasileiro é lista fechada e pública: 5 570 nomes cabem num arquivo. Combina com site estático e sem servidor."
    },
    {
     "t": "Provedor pago (Mapbox, Google)",
     "c": "custa todo mês, para sempre, e cresce com o uso",
     "p": "Resolve o mundo inteiro de uma vez — que é mais do que precisamos agora.",
     "rec": false
    }
   ],
   "sem_decidir": "A lista de lugares continua escrita à mão."
  },
  {
   "id": 8,
   "grupo": "escala",
   "doc": "pergunta 8 · PARTE I.1",
   "pergunta": "Aceitar a ODbL na camada do OpenStreetMap?",
   "trava": "Já está respondida tecnicamente: guardar POIs do OSM num banco nosso e vender a partir dele obriga a oferecer esse banco legível por máquina. Falta o seu sim.",
   "opcoes": [
    {
     "t": "Aceitar, e abrir só a camada OSM",
     "c": "a camada OSM fica pública; o resto do banco não",
     "rec": true,
     "p": "O que nos distingue é o Nível 2 e 3 — cadastro oficial e campo nosso. A camada OSM não é o produto."
    },
    {
     "t": "Não usar OSM como fonte de POI",
     "c": "nada a abrir; perde hospital, escola e ponto de referência fora do CNES",
     "p": "Empobrece a ficha em troca de guardar o que não é nosso.",
     "rec": false
    }
   ],
   "sem_decidir": "A camada de POIs fica em suspenso."
  },
  {
   "id": 6,
   "grupo": "venda",
   "doc": "pergunta 6 · PARTE P",
   "pergunta": "A aula precisa de alinhamento com a BNCC?",
   "trava": "A aula de esquistossomose está pronta, com 5 elos e fonte em cada passo. Secretaria de Educação costuma exigir o alinhamento para comprar.",
   "opcoes": [
    {
     "t": "Perguntar a uma secretaria antes de fazer",
     "c": "uma conversa",
     "rec": true,
     "p": "Alinhar à BNCC é trabalho real e específico. Fazer sem saber se é exigido é construir no escuro."
    },
    {
     "t": "Alinhar já, preventivamente",
     "c": "dias de trabalho; pode não ser exigido",
     "p": "Só vale se já houver uma secretaria interessada.",
     "rec": false
    }
   ],
   "sem_decidir": "A aula só serve para quem não exige BNCC."
  },
  {
   "id": 2,
   "grupo": "venda",
   "doc": "pergunta 2",
   "pergunta": "Quem revisa o texto de segurança em inglês e espanhol?",
   "trava": "O molde traduzido resolve o número (38 moldes em três idiomas). Não resolve a aula nem o texto que orienta o que fazer — e errar nisso em outro idioma é grave.",
   "opcoes": [
    {
     "t": "Só vender em português até haver revisor",
     "c": "nenhum; adia o mercado estrangeiro",
     "rec": true,
     "p": "Kyoto e Cusco provam que o motor funciona. Vender sem revisão humana é que não."
    },
    {
     "t": "Revisor pago por peça",
     "c": "custo por texto; some quando o conteúdo cresce",
     "p": "Viável para a ficha; caro para a aula.",
     "rec": false
    }
   ],
   "sem_decidir": "O conteúdo em en/es fica como demonstração, não produto."
  },
  {
   "id": 13,
   "grupo": "melhora",
   "doc": "pergunta 13 · PARTE M.4 · tarefa #50",
   "pergunta": "Criar o estado “verificar no local”?",
   "trava": "Hoje o banco só sabe dizer “sabemos” e “não sabemos”. Falta “isto é sabível, mas só por você, aí” — a cor que a Hogarfax tem e nós não.",
   "opcoes": [
    {
     "t": "Campo na lacuna, não estado novo",
     "c": "pequeno; não multiplica os testes",
     "rec": true,
     "p": "Um quarto estado de afirmação obrigaria a revisar todas as 19 checagens que hoje passam."
    },
    {
     "t": "Quarto estado de afirmação",
     "c": "mais limpo no modelo; muito mais caro em teste",
     "p": "Só se aparecerem outros usos além deste.",
     "rec": false
    }
   ],
   "sem_decidir": "A lacuna continua dizendo só que falta, sem dizer a quem."
  },
  {
   "id": 7,
   "grupo": "melhora",
   "doc": "pergunta 7",
   "pergunta": "Conteúdo de Nível 1 sem número entra citado?",
   "trava": "Aviso consular, recomendação de órgão, orientação de viagem: são úteis e não têm número. A regra atual exige número.",
   "opcoes": [
    {
     "t": "Entra, citado e atribuído, com molde próprio",
     "c": "um molde novo; nunca vira número",
     "rec": true,
     "p": "A ficha paga já faz isso com o texto do PAEBM: cita entre aspas e atribui. O mecanismo existe."
    },
    {
     "t": "Fica fora",
     "c": "nada a fazer; a ficha perde conteúdo real",
     "p": "Simples, e joga fora informação legítima de fonte oficial.",
     "rec": false
    }
   ],
   "sem_decidir": "Continua fora, sem decisão registrada."
  },
  {
   "id": 11,
   "grupo": "melhora",
   "doc": "pergunta 11 · #8b",
   "pergunta": "Resolver a contradição de copyright da SRTM?",
   "trava": "A especificação da SRTM e a página do USGS dizem coisas diferentes sobre uso. A altitude é Nível 1 e vale no mundo todo.",
   "opcoes": [
    {
     "t": "Trocar a base onde houver melhor",
     "c": "trabalho de captação; resolve de vez",
     "rec": true,
     "p": "GMTED e 3DEP não têm a contradição, e nos EUA o 3DEP é melhor. Fora deles, a SRTM continua."
    },
    {
     "t": "Conciliar por escrito com o USGS",
     "c": "uma consulta; resposta incerta",
     "p": "Vale se a troca de base se mostrar cara.",
     "rec": false
    }
   ],
   "sem_decidir": "Vendemos altitude fora do Brasil com a dúvida em aberto."
  },
  {
   "id": 14,
   "grupo": "novo",
   "doc": "pergunta 14 · PARTE M.6 · tarefa #51",
   "pergunta": "O “Hogarfax brasileiro” entra no roadmap?",
   "trava": "“Comprar casa em Ouro Preto” reusa barragem, mancha, declividade e rotas — tudo que já existe. E quem compra casa de R$ 400 mil paga R$ 180 sem pestanejar.",
   "opcoes": [
    {
     "t": "Fica anotado, não entra agora",
     "c": "nenhum; adia a única conta que fecha",
     "rec": true,
     "p": "A responsabilidade jurídica de informar risco a quem compra imóvel é muito maior que a de informar turista. Entrar nisso antes do CNPJ e de um advogado é imprudente."
    },
    {
     "t": "Entra como produto seguinte",
     "c": "é o caminho em que o preço do relatório fecha a conta",
     "p": "Depois do CNPJ, e com texto revisado por alguém de direito.",
     "rec": false
    }
   ],
   "sem_decidir": "Fica anotado, que já é a recomendação."
  }
 ]
};
