"""Generate both static English pages from the Spanish HTML and archive data."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://mannyblom.vercel.app'
TEXT = {
    'Idioma': 'Language', 'Ver proyecto': 'View project',
    'Productos': 'Products', 'Interfaces': 'Interfaces',
    'Gráfica animada para marcas, como las piezas de Mobbex.': 'Motion graphics for brands, including Mobbex.',
    'Animación de producto para mostrar detalles y usos, como en Healthy Baby.': 'Product animation highlighting details and features for Healthy Baby.',
    'Animación de interfaces para plataformas digitales, como las de WillDom.': 'Animated UI walkthroughs for digital platforms, including WillDom.',
    'mannyblom · Filmmaker y motion designer en Córdoba': 'Manny Blom · Filmmaker &amp; motion designer in Córdoba, Argentina',
    'mannyblom · Motion designer en Córdoba': 'Manny Blom · Motion designer and video editor in Argentina',
    'Portfolio de Manny Blom, filmmaker y motion designer de Córdoba, Argentina: fashion films, piezas de marca y motion graphics.': 'Manny Blom is a filmmaker and motion designer based in Córdoba, Argentina. Explore fashion films, brand campaigns and motion graphics.',
    'Manny Blom, motion designer de Córdoba, Argentina: animación de producto, motion graphics e identidad gráfica.': 'Manny Blom creates product animations and visual identities for brands and events. Available for remote video editing and motion design.',
    'mannyblom · Filmmaker y motion designer': 'Manny Blom · Filmmaker and motion designer',
    'Fashion films, piezas de marca y motion graphics, desde Córdoba, Argentina.': 'Fashion films, brand campaigns and motion graphics from Córdoba, Argentina.',
    'Animación de producto, motion graphics e identidad gráfica, desde Córdoba, Argentina.': 'Product animation, motion graphics and remote video editing from Córdoba, Argentina.',
    'Saltar al contenido': 'Skip to content', 'Secciones': 'Sections', 'Archivo': 'Archive',
    'Sobre mí': 'About', 'Servicios': 'Services', 'Escribime': 'Get in touch', 'Menú': 'Menu',
    'Filmmaker y motion designer en Córdoba': 'Filmmaker and motion designer in Córdoba',
    'Filmmaker y': 'Filmmaker &amp;', 'en Córdoba': 'in Córdoba',
    'Soy Manny Blom. Filmo y edito campañas de moda y piezas de marca, y animo motion graphics para productos y eventos.': 'I’m Manny Blom. I shoot and edit fashion films and brand campaigns, and create motion graphics for products and events.',
    'Animo productos e identidades visuales para marcas y eventos. Estoy disponible para edición y motion design a distancia.': 'I animate products and visual identities for brands and events. I’m available for remote video editing and motion design.',
    'Ver trabajos': 'View work', 'Ver proyectos': 'View projects', 'Base': 'Based in',
    'Disponibilidad': 'Availability', 'Freelance y full-time': 'Freelance and full-time',
    'Reel de motion design (video de prueba)': 'Motion design reel', 'Pausar': 'Pause',
    'Buscar por nombre, tipo o año': 'Search by name, type or year', 'Filtrar por rubro': 'Filter by category',
    'Todos los rubros': 'All categories', 'Limpiar': 'Clear',
    'No hay coincidencias. Probá con otro nombre o año.': 'No matches. Try another name or year.',
    '(ver el trabajo completo)': '(view full project)', 'Moda': 'Fashion',
    'Arquitectura e interiores': 'Architecture and interiors', 'Eventos': 'Events',
    'Gastronomía': 'Food and drink', 'Marcas y productos': 'Brands and products',
    'Turismo y paisajes': 'Travel and landscapes',
    'Hola, soy Manny: animador y filmmaker': 'Hi, I’m Manny, an animator and filmmaker from',
    'cordobés': 'Córdoba', 'Ver archivo': 'View archive', 'Ver motion': 'View motion work',
    'Campañas de temporada para marcas de moda, como Maycla, Level Six o Clan.': 'Seasonal campaigns for fashion brands including Maycla, Level Six and Clan.',
    'Filmación y edición': 'Filming and editing',
    'Rodaje y montaje en locación, como el de Hielo y Aventura en El Calafate.': 'Location shoots and editing, including Hielo y Aventura in El Calafate.',
    'Animación de producto e identidad gráfica, en su propia página.': 'Explore product animation and visual identity projects.',
    'Contacto': 'Contact', 'Contame qué querés filmar o animar.': 'What would you like to film or animate?',
    'Pasame las fechas y el alcance del proyecto. Viajo para rodajes en Sudamérica y puedo evaluar otros destinos según la producción.': 'Send me your timeline and project scope. I travel for shoots across South America and can consider other destinations depending on the project.',
    'Mail': 'Email', 'Copiar mail': 'Copy email', '(abre WhatsApp)': '(opens WhatsApp)',
    '(abre Instagram)': '(opens Instagram)', 'Pausar el nombre': 'Pause scrolling text',
    'Tipografía Archivo, de Omnibus-Type.': 'Archivo typeface by Omnibus-Type.',
    'Cerrar': 'Close', 'Piezas del proyecto. Usá las flechas para recorrerlas.': 'Project gallery. Use the arrow keys to browse.',
    'Pieza anterior': 'Previous item', 'Pieza siguiente': 'Next item', 'Copiar enlace': 'Copy link',
    'Copiar enlace del proyecto': 'Copy project link', 'Siguiente trabajo': 'Next project',
    'Ver en Instagram': 'View on Instagram', 'Ver en Behance': 'View on Behance',
}
# Keep client names and campaign titles intact.
KINDS = {
    'Cobertura de evento': 'Event coverage', 'Cobertura': 'Event coverage',
    'Con Outdoor Partners': 'With Outdoor Partners', 'Edición Academia Village': 'Academia Village edition',
    'Edición Pocito': 'Pocito edition', 'Film de arquitectura': 'Architecture film',
    'Film de campaña': 'Campaign film', 'Film de evento': 'Event film',
    'Film de interiorismo': 'Interior design film', 'Film de producto': 'Product film',
    'Film de turismo': 'Travel film', 'Film gastronómico': 'Food film',
    'Film institucional': 'Corporate film', 'Film y edición': 'Filming and editing',
    'Registro personal': 'Personal project', 'Animación de app': 'App animation',
    'Animación de interfaces': 'UI animation', 'Animación para pantallas': 'Screen animation',
    'Animación': 'Animation', 'Producto': 'Product', 'Tipografía animada': 'Kinetic typography',
    'Alto Invierno': 'Midwinter', 'Alto Verano y Navidad': 'High summer and Christmas',
    'Día del Padre': 'Father’s Day', 'Invierno 25': 'Winter 25', 'Verano': 'Summer',
    'Primavera Verano': 'Spring/Summer', 'Uniformes': 'Uniforms', 'Institucional': 'Corporate',
    'Institucional y Reconocimiento': 'Corporate and recognition videos',
    'Reconocimiento y Gestión de Talento': 'Recognition and talent management',
    'Identidad y Hack20': 'Visual identity and Hack20', 'Logros 2024': '2024 highlights',
    'Nueva casa y Propuesta de valor': 'New home and value proposition',
}

def translate_kind(kind):
    parts = kind.split(' · ')
    for i, part in enumerate(parts):
        if part in KINDS:
            parts[i] = KINDS[part]
        elif part.startswith(('Drops ', 'Wave, ', 'Mobbex ', 'Prominente ', 'FFA ', 'Tech4Impact ',
                              'El Durazno ', 'Cosquín Rock ', 'Point One ', 'On the Line,')):
            parts[i] = part.replace(' y ', ' and ')
    return ' · '.join(parts)

def build(motion):
    source = ROOT / ('motion.html' if motion else 'index.html')
    html = source.read_text()
    es, en = ('/motion', '/en/motion') if motion else ('/', '/en')
    html = html.replace('lang="es-AR"', 'lang="en"').replace('content="es_AR"', 'content="en_US"')
    html = html.replace(f'content="{SITE}{es}"', f'content="{SITE}{en}"')
    html = html.replace(f'rel="canonical" href="{SITE}{es}"', f'rel="canonical" href="{SITE}{en}"')
    html = html.replace('href="/"', 'href="/en"').replace('href="/motion"', 'href="/en/motion"')
    html = html.replace('<span lang="es" aria-current="true" aria-label="Español">ES</span>',
                        f'<a data-language href="{es}?lang=es" hreflang="es" lang="es" aria-label="Ver en español">ES</a>')
    html = html.replace(f'<a data-language href="{en}?lang=en" hreflang="en" lang="en" aria-label="View in English">EN</a>',
                        '<span lang="en" aria-current="true" aria-label="English">EN</span>')
    html = html.replace('"assets/', '"/assets/')
    html = html.replace(', assets/', ', /assets/')
    html = html.replace('Consulta%20desde%20el%20portfolio', 'Project%20inquiry')
    html = re.sub(r'(https://wa.me/\d+\?text=)[^"]+', r'\1Hi%20Manny%2C%20I%20saw%20your%20portfolio%20and%20would%20like%20to%20discuss%20a%20project.', html)
    html = html.replace('"jobTitle": "Filmmaker y motion designer"', '"jobTitle": "Filmmaker and motion designer"')
    html = re.sub(r'(\d+) (?:trabajos|proyectos) ·', r'\1 projects ·', html)
    html = re.sub(r'(\d+) piezas?(?=</span>)',
                  lambda m: m[1] + (' item' if m[1] == '1' else ' items'), html)
    for es_text, en_text in TEXT.items():
        html = html.replace('>'+es_text+'<', '>'+en_text+'<').replace('="'+es_text+'"', '="'+en_text+'"')
        html = html.replace('>'+es_text+' <', '>'+en_text+' <')
    match = re.search(r'id="archivo-data">([\s\S]*?)</script>', html)
    data = json.loads(match[1])
    for work in data.values():
        work['kind'] = translate_kind(work['kind'])
        if 'role' in work:
            work['role'] = TEXT[work['role']]
    html = html[:match.start(1)] + '\n' + json.dumps(data, ensure_ascii=False, indent=2) + '\n    ' + html[match.end(1):]
    html = re.sub(r'(<span class="arch__kind">)([^<]+)(</span>)', lambda m: m[1]+translate_kind(m[2])+m[3], html)
    html = html.replace('<!doctype html>', '<!doctype html>\n<!-- Generated by tools/english.py -->')
    dest = ROOT / 'en' / source.name
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(html)

if __name__ == '__main__':
    build(False)
    build(True)
