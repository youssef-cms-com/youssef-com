"""Self-contained outline icons and real country flags for the v11 interface.
Pure presentation helpers; no commission or database logic.
"""
from html import escape

_ICON = {
    'home': '<path d="m3 10 9-7 9 7"/><path d="M5 9v12h14V9"/><path d="M9 21v-7h6v7"/>',
    'package': '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="M3 8v9l9 5 9-5V8"/><path d="M12 13v9"/>',
    'upload': '<path d="M12 16V3m-5 5 5-5 5 5"/><path d="M4 16v4h16v-4"/>',
    'target': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    'receipt': '<path d="M4 3h16v18l-4-2-4 2-4-2-4 2V3Z"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    'trending-up': '<path d="m3 17 6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    'wallet': '<rect x="3" y="6" width="18" height="15" rx="2"/><path d="M3 10h18"/><path d="M16 15h2"/>',
    'credit-card': '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
    'users': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a15 15 0 0 1 0 18M12 3a15 15 0 0 0 0 18"/>',
    'chart': '<path d="M4 20V10m5 10V4m5 16v-7m5 7V8"/><path d="M2 20h20"/>',
    'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4M17 3v4M3 10h18"/>',
    'coins': '<circle cx="8" cy="8" r="5"/><path d="M8 6v4M6 8h4"/><path d="M13 11a5 5 0 1 1-2 9"/><path d="M16 14v4M14 16h4"/>',
    'map-pin': '<path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
    'shield': '<path d="m12 2 9 4v6c0 5-3.5 8.5-9 10-5.5-1.5-9-5-9-10V6l9-4Z"/><path d="m9 12 2 2 4-4"/>',
    'plus': '<path d="M12 5v14M5 12h14"/>',
    'log-out': '<path d="M10 17l5-5-5-5M15 12H3"/><path d="M12 3h7a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-7"/>',
    'bell': '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9"/><path d="M10 21h4"/>',
    'refresh': '<path d="M20 11a8 8 0 0 0-14-5L3 9"/><path d="M3 3v6h6"/><path d="M4 13a8 8 0 0 0 14 5l3-3"/><path d="M21 21v-6h-6"/>',
    'moon': '<path d="M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5a8.5 8.5 0 1 0 11 11Z"/>',
    'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    'check': '<path d="m5 12 4 4L19 6"/>',
    'check-circle': '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    'truck': '<path d="M3 5h11v12H3Z"/><path d="M14 9h4l3 4v4h-7Z"/><circle cx="7" cy="18" r="2"/><circle cx="18" cy="18" r="2"/>',
    'tag': '<path d="M3 4h9l9 9-8 8-9-9V4Z"/><circle cx="8" cy="9" r="1"/>',
    'percent': '<circle cx="7" cy="7" r="2"/><circle cx="17" cy="17" r="2"/><path d="m5 19 14-14"/>',
    'alert': '<path d="m12 3 10 18H2L12 3Z"/><path d="M12 9v5m0 3h.01"/>',
    'arrow-right': '<path d="M5 12h14m-6-6 6 6-6 6"/>',
    'file-text': '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6M8 13h8M8 17h8"/>',
    'activity': '<path d="M2 12h4l3-7 5 14 3-7h5"/>',
    'filter': '<path d="M4 5h16l-6 7v6l-4 2v-8L4 5Z"/>',
    'layers': '<path d="m12 2 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5M3 17l9 5 9-5"/>',
    'sparkles': '<path d="m12 3 2.2 6.8L21 12l-6.8 2.2L12 21l-2.2-6.8L3 12l6.8-2.2L12 3Z"/>',
    'boxes': '<path d="M12 2.5 16.5 5v5L12 12.5 7.5 10V5Z"/><path d="M7.5 5 12 7.5 16.5 5M12 7.5v5"/><path d="M7 11.5 11.5 14v5L7 21.5 2.500 19v-5Z"/><path d="M17 11.500 21.500 14v5L17 21.500 12.500 19v-5Z"/>',
    'search': '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    'camera': '<path d="M4 7h3l2-3h6l2 3h3a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1Z"/><circle cx="12" cy="13" r="4"/>',
    'menu': '<path d="M4 6h16M4 12h16M4 18h16"/>',
    'x': '<path d="M18 6 6 18M6 6l12 12"/>',
    'grid': '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
}
_COUNTRY = {'MAROC':'ma','MOROCCO':'ma','RDC':'cd','LEBANON':'lb','LIBAN':'lb','CAMEROUN':'cm','GABON':'ga','CONGO':'cg','MALI':'ml','GUINEE':'gn','TOGO':'tg','BENIN':'bj','TCHAD':'td','BURKINA_FASO':'bf','TUNISIA':'tn','UAE':'ae','ITALY':'it'}

def ui_icon(name, size=18, css_class=''):
    """Return an accessible, consistent Lucide-style outline SVG."""
    paths=_ICON.get(name,_ICON['package'])
    return (f'<svg class="ui-icon {escape(css_class,quote=True)}" width="{int(size)}" height="{int(size)}" '
            f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')

def country_flag(code, label=''):
    """Real flag image, independent of the visitor's emoji font support."""
    iso=_COUNTRY.get(str(code or '').upper())
    if not iso:
        return ui_icon('globe',20,'flag-fallback')
    alt=escape('Drapeau '+str(label or code),quote=True)
    return f'<img class="country-flag-img" src="https://flagcdn.com/w40/{iso}.png" width="28" height="20" alt="{alt}" loading="lazy" decoding="async">'
