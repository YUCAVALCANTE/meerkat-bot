"""Arte do Meerkat.bot: serigrafia. Camadas chapadas de tinta, levemente fora de registro,
com retícula de pontos nas sombras e falhas de tinta da tela de seda."""
PAPEL = "#f2e7d0"
AZUL = "#25284a"     # tinta-chave (traço)
AREIA = "#e7b45a"    # camada 1: modelo
CORAL = "#e0553c"    # camada 2: memória
ROSA = "#f0a0a8"     # camada 3: busca
VERDE = "#2b8c84"    # camada 4: ferramentas
CREME = "#f7dfb0"    # camada 5: avaliação (realces)
PELO = "#d9b07a"
PELO_C = "#efd3a1"
PELO_E = "#a87a4c"

def defs(k):
    return f'''<defs>
<filter id="{k}-tela" x="-5%" y="-5%" width="110%" height="110%">
 <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="1" seed="11" result="g"/>
 <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.1 1.5" result="m"/>
 <feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="4" result="n"/>
 <feDisplacementMap in="SourceGraphic" in2="n" scale="2.2" xChannelSelector="R" yChannelSelector="G" result="d"/>
 <feComposite in="d" in2="m" operator="in"/></filter>
<filter id="{k}-chave" x="-5%" y="-5%" width="110%" height="110%">
 <feTurbulence type="fractalNoise" baseFrequency=".05" numOctaves="2" seed="7" result="n"/>
 <feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G" result="d"/>
 <feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="1" seed="2" result="g"/>
 <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -.8 1.45" result="m"/>
 <feComposite in="d" in2="m" operator="in"/></filter>
<pattern id="{k}-ret" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="3.5" cy="3.5" r="1.7" fill="{AZUL}"/></pattern>
<pattern id="{k}-ret2" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="3.5" cy="3.5" r="2.6" fill="{AZUL}"/></pattern>
<pattern id="{k}-retc" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(15)"><circle cx="4" cy="4" r="2.2" fill="{CORAL}"/></pattern>
<pattern id="{k}-retp" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="4.5" cy="4.5" r="2" fill="{PAPEL}"/></pattern>
</defs>'''

def camada(k, inner, dx=0, dy=0, op=1, modo="multiply"):
    """Uma passada de tinta: chapada, multiplicada sobre as de baixo, com leve desvio de registro."""
    return f'<g filter="url(#{k}-tela)" transform="translate({dx} {dy})" style="mix-blend-mode:{modo}" opacity="{op}">{inner}</g>'

def chave(k, inner):
    """A última tela, a tinta-chave azul-escura com o traço."""
    return f'<g filter="url(#{k}-chave)">{inner}</g>'

def retic(k, d, forte=False, op=.55):
    return f'<path d="{d}" fill="url(#{k}-{"ret2" if forte else "ret"})" opacity="{op}"/>'
