# -*- coding: utf-8 -*-
"""O NOME DO APP, NUM LUGAR SÓ.

O nome definitivo não está decidido. A tarefa #46 ("Marca e nome, do
zero") continua aberta: COTA, MARCO e MIRA foram recusados pelo dono do
projeto, e a busca de anterioridade no INPI (classes 9, 41 e 42) ainda
não foi feita -- sem ela, qualquer nome escolhido é um palpite caro.

Enquanto isso, o site demonstrativo precisa de ALGUMA palavra na barra
e nas telas, porque uma barra vazia não demonstra app nenhum. Essa
palavra é um EXEMPLO, e está aqui para ser trocada numa linha quando a
decisão vier.

  >>> from nome import APP
  >>> APP
  'SafeTrip'

"Sinal Verde" continua sendo o nome do PROJETO: o repositório, os
documentos, o relatório para o Fábio. O que saiu das telas foi o nome
do PRODUTO, porque apresentar o protótipo com um nome que ainda não é
o nome ensina o leitor a chamá-lo de uma coisa que vai mudar.
"""

# A palavra que aparece na barra, no título das páginas e nas telas.
# Trocar AQUI, e só aqui, quando o nome for decidido.
APP = "SafeTrip"

# Como ela aparece na barra, onde a segunda metade vai em verde-claro.
# Um nome de uma palavra só não se parte: fica inteiro, e o <i> some.
APP_HTML = "Safe<i>Trip</i>"

# A linha que diz, no rodapé, que o nome é provisório. Sai do site no
# dia em que APP deixar de ser um exemplo.
AVISO = ("O nome do app ainda não foi escolhido. "
         "&ldquo;SafeTrip&rdquo; aqui é um exemplo.")
