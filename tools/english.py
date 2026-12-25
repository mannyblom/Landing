"""Generate both static English pages from the Spanish HTML and archive data."""
import json
from html import unescape
import re
from urllib.parse import quote

SITE = 'https://mannyblom.vercel.app'
TEXT = {
    'Organizar archivo': 'Organize archive', 'Por marca': 'By brand', 'Por año': 'By year',
    'Proyectos de la marca': 'Brand projects', 'Más proyectos de la marca': 'More brand projects',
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
    'Marcas en el archivo': 'Featured brands',
    'Contacto': 'Contact', '¿Qué querés filmar?': 'What would you like to shoot?',
    'Contame qué tenés en mente, dónde sería el rodaje y para cuándo necesitás el video. Viajo por Sudamérica y evalúo otros destinos según el proyecto.': 'Tell me what you have in mind, where you’d like to shoot and when you need the video. I travel across South America and consider other destinations depending on the project.',
    '¿Qué querés animar o editar?': 'What would you like to animate or edit?',
    'Trabajo a distancia en edición de video y motion design. Contame qué piezas necesitás, con qué material contás y cuál es tu fecha de entrega.': 'I work remotely on video editing and motion design. Tell me what you need, what footage or design files you have and when you’d like the work delivered.',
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

def contact_links(html, motion, english):
    """Prefill drafts without changing the address or phone number."""
    if english:
        subject = 'Motion design and video editing inquiry' if motion else 'Film production inquiry'
        intro = 'Hi Manny, are you available for a motion design or editing project?' if motion else 'Hi Manny, are you available for a shoot?'
        details = ['Deliverables:', 'Available assets:'] if motion else ['Project:', 'Shoot location and dates:']
        details += ['Delivery deadline:', 'Estimated budget (optional):']
    else:
        subject = 'Consulta de motion design y edición' if motion else 'Consulta de producción audiovisual'
        intro = 'Hola Manny, ¿tenés disponibilidad para un proyecto de animación o edición?' if motion else 'Hola Manny, ¿tenés disponibilidad para un rodaje?'
        details = ['Piezas que necesito:', 'Material disponible:'] if motion else ['Proyecto:', 'Lugar y fechas del rodaje:']
        details += ['Fecha de entrega:', 'Presupuesto estimado (opcional):']
    body = quote('\r\n'.join([intro, '', *details]), safe='')
    email = f'?subject={quote(subject)}&amp;body={body}'
    html = re.sub(r'(href="mailto:[^?"]+)\?[^"]*', lambda m: m[1] + email, html)
    return re.sub(r'(href="https://wa.me/\d+\?text=)[^"]*', lambda m: m[1] + body, html)


def translate(html, motion):
    es, en = ('/motion', '/en/motion') if motion else ('/', '/en')
    html = html.replace('property="og:locale:alternate" content="en_US"', 'property="og:locale:alternate" content="es_AR"')
    html = html.replace('lang="es-AR"', 'lang="en"').replace('content="es_AR"', 'content="en_US"', 1)
    html = html.replace(f'content="{SITE}{es}"', f'content="{SITE}{en}"')
    html = html.replace(f'rel="canonical" href="{SITE}{es}"', f'rel="canonical" href="{SITE}{en}"')
    html = html.replace('href="/"', 'href="/en"').replace('href="/motion"', 'href="/en/motion"')
    html = html.replace('<span lang="es" aria-current="true" aria-label="Español">ES</span>',
                        f'<a data-language href="{es}?lang=es" hreflang="es" lang="es" aria-label="ES · Ver en español">ES</a>')
    html = html.replace(f'<a data-language href="{en}?lang=en" hreflang="en" lang="en" aria-label="EN · View in English">EN</a>',
                        '<span lang="en" aria-current="true" aria-label="English">EN</span>')
    html = html.replace('"assets/', '"/assets/')
    html = html.replace(', assets/', ', /assets/')
    html = contact_links(html, motion, english=True)
    html = html.replace('"jobTitle": "Filmmaker y motion designer"', '"jobTitle": "Filmmaker and motion designer"')
    for es_text, en_text in TEXT.items():
        html = html.replace('>'+es_text+'<', '>'+en_text+'<').replace('="'+es_text+'"', '="'+en_text+'"')
        html = html.replace('>'+es_text+' <', '>'+en_text+' <')
    def translate_schema(match):
        entity = json.loads(match[1])
        if entity['@type'] == 'CollectionPage':
            entity.update(url=SITE+en, inLanguage='en', name=unescape(TEXT[entity['name']]))
            entity['@id'] = SITE+en+'#portfolio'
        return '<script type="application/ld+json">\n' + json.dumps(entity, ensure_ascii=False, indent=2) + '\n</script>'
    html = re.sub(r'<script type="application/ld\+json">(.*?)</script>', translate_schema, html, flags=re.S)
    return html

if __name__ == '__main__':
    from build import main
    main()
