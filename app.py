from functools import wraps
import os
import sqlite3
from datetime import datetime
from urllib.parse import quote_plus
from flask import Flask, request, redirect, url_for, session, flash, render_template_string, abort

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or os.urandom(32)
DB = os.path.join(os.path.dirname(__file__), 'healthcare.db')
ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')
OFFICIAL_SOURCE = 'https://www.zpsatara.gov.in/en/satara-district-primary-health-centers-phcs-list/'

# Names and talukas below are taken from the Zilla Parishad Satara PHC directory.
# Resource counts, doctor names, departments, timings, and medicine information are DEMO DATA.
PHCS = [
 ('Bamnoli','Jawali'),('Kelghar','Jawali'),('Kudal','Jawali'),('Kusumbi','Jawali'),('Saigaon','Jawali'),
 ('Helgaon','Karad'),('Indoli','Karad'),('Kale','Karad'),('Kole','Karad'),('Maskarwadi','Karad'),('Masur','Karad'),('Mhasoli','Karad'),('Rethare Bk','Karad'),('Sadashivgad','Karad'),('Supane','Karad'),('Umbraj','Karad'),('Wadgaon Haweli','Karad'),('Yelgaon','Karad'),('Yewati','Karad'),
 ('Aahire','Khandala'),('Loham','Khandala'),('Lonand','Khandala'),('Shirwal','Khandala'),
 ('Diskal','Khatav'),('Gursale','Khatav'),('Katarkhatav','Khatav'),('Khatav','Khatav'),('Mayani','Khatav'),('Nimsode','Khatav'),('Padal','Khatav'),('Pusegaon','Khatav'),('Pusesavali','Khatav'),
 ('Kinhai','Koregaon'),('Rahimatpur','Koregaon'),('Satararoad','Koregaon'),('Palashi Koregaon','Koregaon'),('Tadwale','Koregaon'),('Wathar Kiroli','Koregaon'),('Wathar Station','Koregaon'),
 ('Pachagani','Mahabaleshwar'),('Taldev','Mahabaleshwar'),('Tapola','Mahabaleshwar'),
 ('Malawadi','Man'),('Mardi','Man'),('Mhaswad','Man'),('Palashi Man','Man'),('Pulkoti','Man'),('Shingnapur','Man'),
 ('Chafal','Patan'),('Helwak','Patan'),('Kalgaon','Patan'),('Keral','Patan'),('Malharpeth','Patan'),('Marali','Patan'),('Morgiri','Patan'),('Murud','Patan'),('Salave','Patan'),('Sanbur','Patan'),('Sonawade','Patan'),('Talmawale','Patan'),('Tarale','Patan'),
 ('Barad','Phaltan'),('Bibi','Phaltan'),('Giravi','Phaltan'),('Rajale','Phaltan'),('Sakharwadi','Phaltan'),('Taradgaon','Phaltan'),('Tathvada','Phaltan'),
 ('Angapur Vandan','Satara'),('Chinchaner Vandan','Satara'),('Kanher','Satara'),('Kshetramahuli','Satara'),('Kumthe','Satara'),('Limb','Satara'),('Nagthane','Satara'),('Nandgaon','Satara'),('Parali','Satara'),('Thoseghar','Satara'),('Vaduth','Satara'),('Venegaon','Satara'),
 ('Bavdhan','Wai'),('Bhuinj','Wai'),('Kavathe','Wai'),('Malatpur','Wai')
]

STYLE = '''
:root{--blue:#175b9c;--blue2:#eaf3fc;--ink:#18324b;--muted:#66788a;--line:#dce6ef;--bg:#f5f8fc;--green:#18794e;--amber:#fff4d6}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,-apple-system,Segoe UI,Arial,sans-serif}a{color:var(--blue)}.top{background:#fff;border-bottom:1px solid var(--line);padding:15px max(16px,calc((100% - 1180px)/2));display:flex;align-items:center;justify-content:space-between;gap:15px}.brand{font-weight:850;font-size:18px;color:var(--ink);text-decoration:none}.brand b{color:var(--blue)}.nav{display:flex;gap:12px;align-items:center;flex-wrap:wrap}.nav a{text-decoration:none;font-weight:650;font-size:13px}.wrap{max-width:1180px;margin:auto;padding:26px 18px}.hero{background:linear-gradient(115deg,#123f70,#1e75b5);color:white;border-radius:20px;padding:34px;display:grid;grid-template-columns:1.5fr 1fr;gap:24px;align-items:center}.hero h1{font-size:clamp(28px,4vw,42px);line-height:1.15;margin:8px 0 12px}.hero p{max-width:680px;color:#e1efff;margin:0}.tag{font-size:11px;letter-spacing:1.2px;font-weight:800}.hero-note{background:#ffffff18;border:1px solid #ffffff35;border-radius:14px;padding:18px}.hero-note strong{font-size:27px;display:block}.searchbox,.panel,.card,.stat{background:white;border:1px solid var(--line);border-radius:14px;padding:18px;box-shadow:0 5px 20px #17324b08}.searchbox{margin:18px 0}.filters{display:grid;grid-template-columns:2fr 1fr auto;gap:10px}input,select{width:100%;min-width:0;border:1px solid #cedbe6;border-radius:9px;padding:11px 12px;font:inherit;background:white;color:var(--ink)}.btn{border:0;border-radius:9px;background:var(--blue);color:white;padding:11px 15px;font:inherit;font-weight:750;cursor:pointer;text-decoration:none;display:inline-block;text-align:center}.btn.light{background:#fff;color:var(--blue);border:1px solid var(--line)}.btn.small{font-size:12px;padding:8px 11px}.sectionhead{display:flex;justify-content:space-between;align-items:end;gap:12px;margin:26px 0 13px}.sectionhead h2{margin:0;font-size:23px}.muted,.hint{color:var(--muted)}.hint{font-size:12px}.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.card{display:flex;flex-direction:column;gap:8px}.card h3{font-size:18px;margin:0}.type{display:inline-block;width:max-content;max-width:100%;font-size:11px;font-weight:800;background:var(--blue2);color:var(--blue);padding:4px 8px;border-radius:6px}.card .loc{color:var(--muted);font-size:13px}.card .btn{margin-top:auto}.sample{background:var(--amber);color:#70520d;border:1px solid #f2e2ad;padding:10px 12px;border-radius:9px;font-size:12px}.detailhead{display:flex;justify-content:space-between;align-items:start;gap:15px;flex-wrap:wrap}.detailhead h1{margin:6px 0;font-size:clamp(26px,4vw,36px)}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0}.stat p{margin:0 0 4px;color:var(--muted);font-size:12px}.stat strong{font-size:27px}.detailgrid{display:grid;grid-template-columns:1fr 1fr;gap:15px}.panel h2{margin:0 0 13px;font-size:19px}.kv{display:grid;grid-template-columns:150px 1fr;gap:8px;padding:9px 0;border-bottom:1px solid #edf1f5}.kv:last-child{border-bottom:0}.kv span:first-child{color:var(--muted)}.pills{display:flex;gap:7px;flex-wrap:wrap}.pill{border:1px solid var(--line);border-radius:30px;padding:6px 10px;font-size:12px}.doctor{border:1px solid var(--line);border-radius:10px;padding:12px;margin:9px 0}.doctor strong{display:block}.footer{text-align:center;color:var(--muted);font-size:12px;padding:26px}.login{max-width:420px;margin:5vh auto}.login form{display:grid;gap:13px}.formgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.formgrid label{font-size:12px;font-weight:750;display:grid;gap:5px}.flash{padding:10px 12px;border-radius:8px;margin:12px 0;background:#e7f7ed;color:#17643b}.flash.error{background:#ffeded;color:#9d2727}.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%;white-space:nowrap}td,th{padding:11px;border-bottom:1px solid var(--line);text-align:left;font-size:13px}th{font-size:11px;color:var(--muted);text-transform:uppercase}.actions{display:flex;gap:6px;align-items:center}.actions form{margin:0}.empty{padding:28px;text-align:center;color:var(--muted)}
.admin-head{display:flex;justify-content:space-between;align-items:flex-start;gap:18px;flex-wrap:wrap;margin-bottom:20px}.admin-head h1{margin:5px 0;font-size:clamp(27px,4vw,36px);letter-spacing:-.7px}.admin-kicker{font-size:11px;letter-spacing:1.5px;font-weight:850;color:var(--blue)}
.admin-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:13px;margin:18px 0}.admin-stat{background:#fff;border:1px solid var(--line);border-radius:15px;padding:17px;box-shadow:0 5px 20px #17324b08}.admin-stat .label{font-size:12px;color:var(--muted);font-weight:650}.admin-stat strong{display:block;font-size:29px;letter-spacing:-1px;margin:4px 0}.admin-stat small{font-size:11px;color:var(--muted)}.admin-stat.blue{border-top:3px solid #2778bd}.admin-stat.green{border-top:3px solid #239568}.admin-stat.amber{border-top:3px solid #d99a24}.admin-stat.purple{border-top:3px solid #8065c8}
.admin-section{margin-top:17px}.admin-section h2{font-size:18px;margin:0 0 5px}.admin-section-head{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:13px}.admin-alerts{display:grid;grid-template-columns:1fr 1fr;gap:13px}.alert-list{display:grid;gap:8px}.alert-row{display:flex;justify-content:space-between;gap:10px;align-items:center;border:1px solid #f0e2c4;background:#fffaf0;padding:10px 12px;border-radius:10px;font-size:13px}.alert-row strong{color:#875b0b}.alert-ok{background:#eef8f2;border:1px solid #cce9d7;color:#216543;padding:13px;border-radius:10px;font-size:13px}
.admin-filter{display:grid;grid-template-columns:2fr 1fr auto;gap:9px}.admin-table td{vertical-align:middle}.stock-form{display:flex;align-items:center;gap:6px}.stock-form input{width:70px;padding:7px;font-size:12px}.stock-value{font-weight:800}.status-low{display:inline-block;background:#fff0df;color:#98520c;border-radius:20px;padding:4px 8px;font-size:11px;font-weight:800}.status-ok{display:inline-block;background:#eaf7ef;color:#247044;border-radius:20px;padding:4px 8px;font-size:11px;font-weight:800}.activity-list{display:grid;gap:0}.activity-item{display:flex;justify-content:space-between;gap:15px;padding:11px 0;border-bottom:1px solid #edf1f5;font-size:13px}.activity-item:last-child{border-bottom:0}.admin-note{background:#fff7e4;border:1px solid #f0dfb4;color:#70520d;padding:12px 14px;border-radius:11px;font-size:12px}.settings-form{display:flex;gap:10px;align-items:end;flex-wrap:wrap}.settings-form label{font-size:12px;font-weight:750;display:grid;gap:5px}.settings-form input{width:110px}
@media(max-width:850px){.admin-grid{grid-template-columns:repeat(2,1fr)}.admin-alerts{grid-template-columns:1fr}}@media(max-width:560px){.admin-grid{gap:8px}.admin-stat{padding:12px}.admin-stat strong{font-size:23px}.admin-filter{grid-template-columns:1fr}.stock-form{flex-wrap:wrap}}
@media(max-width:850px){.cards{grid-template-columns:repeat(2,1fr)}.hero{grid-template-columns:1fr}.stats{grid-template-columns:repeat(2,1fr)}.detailgrid{grid-template-columns:1fr}.formgrid{grid-template-columns:repeat(2,1fr)}}@media(max-width:560px){.wrap{padding:18px 12px}.top{padding:13px;align-items:flex-start}.brand{font-size:15px}.cards{grid-template-columns:1fr}.filters{grid-template-columns:1fr}.hero{padding:23px}.stats{gap:8px}.stat{padding:12px}.stat strong{font-size:22px}.formgrid{grid-template-columns:1fr}.kv{grid-template-columns:120px 1fr}}
'''

BASE = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{ title }} | Satara District Healthcare Portal</title><style>''' + STYLE + '''</style></head><body><header class="top"><a class="brand" href="{{ url_for('home') }}"><b>✚</b> Satara District <span class="muted">Healthcare Portal</span></a><nav class="nav"><a href="{{ url_for('home') }}">Find a facility</a>{% if session.get('logged_in') %}<a href="{{ url_for('officials') }}">Officials dashboard</a><form method="post" action="{{ url_for('logout') }}" style="margin:0"><button class="btn light small">Log out</button></form>{% else %}<a href="{{ url_for('login') }}">Officials login</a>{% endif %}</nav></header><main class="wrap">{% with msgs=get_flashed_messages(with_categories=true) %}{% for category,message in msgs %}<div class="flash {{ category }}">{{ message }}</div>{% endfor %}{% endwith %}{{ content|safe }}</main><footer class="footer">District Healthcare Monitoring and Management System · Student PBL prototype<br>Facility directory source: <a href="''' + OFFICIAL_SOURCE + '''" target="_blank" rel="noopener">Zilla Parishad Satara PHC list</a>. Resource and doctor details are sample data unless marked verified.</footer></body></html>'''

HOME = '''<section class="hero"><div><div class="tag">PUBLIC HEALTHCARE DIRECTORY · SATARA, MAHARASHTRA</div><h1>Find government healthcare near you.</h1><p>Search public hospitals and Primary Health Centres by facility name, town or taluka. Open a facility to view its services and directory information.</p></div><div class="hero-note"><span class="tag">DIRECTORY COVERAGE</span><strong>{{ total }}</strong><span>government healthcare facilities listed</span><p class="hint" style="color:#e1efff">Facility names and talukas are based on the official PHC directory. Other details are labelled sample data.</p></div></section><section class="searchbox"><form class="filters" method="get"><input name="q" value="{{ q }}" placeholder="Search by facility, town or taluka"><select name="type"><option value="">All facility types</option>{% for t in types %}<option value="{{ t }}" {% if selected_type==t %}selected{% endif %}>{{ t }}</option>{% endfor %}</select><button class="btn">Search facilities</button></form></section><div class="sectionhead"><div><h2>Government facilities</h2><div class="muted">{{ facilities|length }} results shown</div></div><span class="type">SAMPLE DATA NOTICE</span></div><section class="cards">{% for h in facilities %}<article class="card"><span class="type">{{ h.facility_type }}</span><h3>{{ h.name }}</h3><div class="loc">📍 {{ h.taluka }} taluka, Satara district</div><p class="hint">Beds, doctors, departments and medicine information are sample entries for demonstration.</p><a class="btn" href="{{ url_for('facility_detail', hid=h.id) }}">View facility details →</a></article>{% else %}<div class="panel empty">No facilities match your search. Try another town or facility type.</div>{% endfor %}</section>'''

DETAIL = '''<div class="detailhead"><div><a href="{{ url_for('home') }}">← Back to directory</a><span class="type" style="display:block;margin-top:12px">{{ h.facility_type }}</span><h1>{{ h.name }}</h1><p class="muted">{{ h.taluka }} taluka · Satara district, Maharashtra</p></div><a class="btn" target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&query={{ (h.name ~ ' ' ~ h.taluka ~ ' Satara Maharashtra')|urlencode }}">Map & directions ↗</a></div><div class="sample">DEMO / SAMPLE DATA: facility name and taluka are based on the official PHC directory where available. Beds, phone, address, opening hours, doctors, departments and medicine status below are illustrative and must be verified before public deployment.</div><section class="stats"><article class="stat"><p>Total beds</p><strong>{{ h.total_beds }}</strong></article><article class="stat"><p>Reported available beds</p><strong>{{ h.available_beds }}</strong></article><article class="stat"><p>Departments listed</p><strong>{{ departments|length }}</strong></article><article class="stat"><p>Doctors listed</p><strong>{{ doctors|length }}</strong></article></section><section class="detailgrid"><article class="panel"><h2>Facility information</h2><div class="kv"><span>Address</span><strong>{{ h.address }}</strong></div><div class="kv"><span>Contact number</span><strong>{{ h.phone }}</strong></div><div class="kv"><span>Opening hours</span><strong>{{ h.opening_hours }}</strong></div><div class="kv"><span>Emergency service</span><strong>{{ h.emergency }}</strong></div><div class="kv"><span>Last updated</span><strong>{{ h.last_updated }}</strong></div><div class="kv"><span>Medicine availability</span><strong>{{ h.medicine_status }}</strong></div></article><article class="panel"><h2>Departments and services</h2><div class="pills">{% for d in departments %}<span class="pill">{{ d.name }}</span>{% endfor %}</div><p class="hint">Department and service listings are examples only and are not confirmation that a service is currently available.</p><h2 style="margin-top:20px">Services</h2><div class="pills">{% for s in services %}<span class="pill">{{ s }}</span>{% endfor %}</div></article><article class="panel"><h2>Doctors</h2>{% for d in doctors %}<div class="doctor"><strong>{{ d.name }}</strong><span>{{ d.specialization }}</span><div class="hint">Department: {{ d.department }}</div><div class="hint">Consultation: {{ d.timings }}</div></div>{% endfor %}<p class="hint">Sample doctor profiles only. No doctor phone numbers are displayed.</p></article><article class="panel"><h2>Location and updates</h2><p>Use the map link above to search for this facility's location. Confirm the address and directions before travelling.</p><div class="sample">Resource information is not real-time. Please contact the facility to confirm beds, timings, services and medicine availability.</div><p class="hint">Official directory: <a href="''' + OFFICIAL_SOURCE + '''" target="_blank" rel="noopener">Zilla Parishad Satara PHC list</a></p></article></section>'''

LOGIN = '''<section class="panel login"><div class="tag">RESTRICTED ACCESS</div><h1>Government officials login</h1><p class="muted">Sign in to manage facility records in this demonstration.</p><form method="post"><label>Username<input name="username" required autocomplete="username"></label><label>Password<input type="password" name="password" required autocomplete="current-password"></label><button class="btn">Sign in</button></form><p class="hint">Configure unique ADMIN_USERNAME and ADMIN_PASSWORD environment variables before deployment. Local fallback credentials are for development only.</p></section>'''

OFFICIALS = r'''
<div class="admin-head"><div><div class="admin-kicker">OFFICIALS PORTAL · RESOURCE CONTROL</div><h1>Admin dashboard</h1><p class="muted">Welcome, {{ username }}. Manage facility directory records and demonstration resources.</p></div><div class="actions"><a class="btn light" href="{{ url_for('medicine_inventory') }}">Medicine inventory</a><span class="type">DEMO ENVIRONMENT</span></div></div>
<div class="admin-note"><b>Demo data notice:</b> Bed counts and medicine stock are manually entered sample values, not live hospital inventory. Do not use these figures for real care or emergency decisions.</div>
<section class="admin-grid"><article class="admin-stat blue"><span class="label">Facilities</span><strong>{{ summary.count }}</strong><small>Listed in directory</small></article><article class="admin-stat green"><span class="label">Total beds</span><strong>{{ summary.total }}</strong><small>Sample capacity</small></article><article class="admin-stat amber"><span class="label">Available beds</span><strong>{{ summary.available }}</strong><small>{{ summary.occupied }} occupied · sample</small></article><article class="admin-stat purple"><span class="label">Primary Health Centres</span><strong>{{ summary.phcs }}</strong><small>PHCs in directory</small></article></section>
<section class="admin-alerts admin-section"><article class="panel"><div class="admin-section-head"><div><h2>Bed availability alerts</h2><div class="hint">At or below {{ bed_threshold }} available beds</div></div><span class="status-low">{{ bed_alerts|length }} alerts</span></div>{% if bed_alerts %}<div class="alert-list">{% for h in bed_alerts[:6] %}<div class="alert-row"><span><b>{{ h.name }}</b><br><span class="hint">{{ h.taluka }} · {{ h.facility_type }}</span></span><strong>{{ h.available_beds }} / {{ h.total_beds }} beds</strong></div>{% endfor %}</div>{% else %}<div class="alert-ok">No facilities are below the configured bed threshold.</div>{% endif %}</article>
<article class="panel"><div class="admin-section-head"><div><h2>Medicine stock alerts</h2><div class="hint">At or below each facility's stock threshold</div></div><span class="status-low">{{ medicine_alerts|length }} alerts</span></div>{% if medicine_alerts %}<div class="alert-list">{% for h in medicine_alerts[:6] %}<div class="alert-row"><span><b>{{ h.medicine_name }}</b><br><span class="hint">{{ h.facility_name }} · {{ h.taluka }} · Threshold {{ h.low_stock_threshold }}</span></span><strong>{{ h.quantity }} units</strong></div>{% endfor %}</div>{% else %}<div class="alert-ok">No facilities are below their medicine stock thresholds.</div>{% endif %}</article></section>
<section class="panel admin-section"><div class="admin-section-head"><div><h2>Add a facility</h2><div class="hint">All resource values entered here are demonstration values.</div></div></div><form class="formgrid" method="post" action="{{ url_for('add_facility') }}"><label>Facility name<input name="name" required></label><label>Facility type<select name="facility_type"><option>PHC</option><option>District Hospital</option><option>Sub-District Hospital</option><option>Rural Hospital</option><option>Rural/Cottage Hospital</option></select></label><label>Taluka<input name="taluka" required></label><label>Total beds · demo<input type="number" min="0" name="total_beds" value="0" required></label><label>Available beds · demo<input type="number" min="0" name="available_beds" value="0" required></label><label>Medicine stock · demo<input type="number" min="0" name="medicine_stock" value="0" required></label><label>Medicine alert threshold<input type="number" min="0" name="medicine_threshold" value="10" required></label><label>Contact · unverified<input name="phone" value="Not verified"></label><div style="align-self:end"><button class="btn">Add facility</button></div></form></section>
<section class="panel admin-section"><div class="admin-section-head"><div><h2>Facility records</h2><div class="hint">{{ facilities|length }} matching records · update demo beds and stock</div></div></div><form class="admin-filter" method="get" action="{{ url_for('officials') }}"><input name="q" value="{{ q }}" placeholder="Search facility or taluka"><select name="type"><option value="">All facility types</option>{% for t in types %}<option value="{{ t }}" {% if selected_type==t %}selected{% endif %}>{{ t }}</option>{% endfor %}</select><button class="btn">Filter</button></form>
<div class="tablewrap" style="margin-top:14px"><table class="admin-table"><thead><tr><th>Facility</th><th>Taluka</th><th>Bed availability</th><th>Medicine stock</th><th>Status</th><th>Last updated</th><th>Manage</th></tr></thead><tbody>{% for h in facilities %}<tr><td><b>{{ h.name }}</b><br><span class="hint">{{ h.facility_type }}</span></td><td>{{ h.taluka }}</td><td><span class="stock-value">{{ h.available_beds }} / {{ h.total_beds }}</span><br><span class="hint">Available / total · demo</span></td><td><form class="stock-form" method="post" action="{{ url_for('update_stock',hid=h.id) }}"><input aria-label="Medicine stock" type="number" min="0" name="medicine_stock" value="{{ h.medicine_stock }}"><input aria-label="Stock alert threshold" type="number" min="0" name="medicine_threshold" value="{{ h.medicine_threshold }}"><button class="btn small">Save</button></form><span class="hint">Stock / threshold · demo</span></td><td>{% if h.available_beds <= bed_threshold or h.medicine_stock <= h.medicine_threshold %}<span class="status-low">Needs attention</span>{% else %}<span class="status-ok">Within thresholds</span>{% endif %}</td><td><span class="hint">{{ h.updated_at or 'Not updated' }}</span></td><td><div class="actions"><a class="btn light small" href="{{ url_for('edit_facility',hid=h.id) }}">Edit</a><form method="post" action="{{ url_for('delete_facility',hid=h.id) }}" onsubmit="return confirm('Delete this facility?')"><button class="btn small" style="background:#a83232">Delete</button></form></div></td></tr>{% else %}<tr><td colspan="7" class="empty">No facilities match these filters.</td></tr>{% endfor %}</tbody></table></div></section>
<section class="panel admin-section"><div class="admin-section-head"><div><h2>Alert settings</h2><div class="hint">Set global bed warning threshold. Medicine thresholds are set per facility.</div></div></div><form class="settings-form" method="post" action="{{ url_for('update_settings') }}"><label>Warn at or below available beds<input type="number" name="bed_threshold" min="0" value="{{ bed_threshold }}" required></label><button class="btn">Save threshold</button></form></section>
<section class="panel admin-section"><div class="admin-section-head"><div><h2>Recent admin activity</h2><div class="hint">Records of dashboard changes in this demo environment.</div></div></div>{% if activity %}<div class="activity-list">{% for item in activity %}<div class="activity-item"><span><b>{{ item.action }}</b> · {{ item.details }}<br><span class="hint">By {{ item.username }}</span></span><span class="hint">{{ item.created_at }}</span></div>{% endfor %}</div>{% else %}<p class="hint">No admin changes recorded yet.</p>{% endif %}</section>
'''

EDIT = r'''
<section class="panel"><a href="{{ url_for('officials') }}">← Back to officials dashboard</a><div class="admin-kicker" style="margin-top:16px">FACILITY RECORD</div><h1>Edit facility</h1><div class="admin-note">All bed and medicine values are demo data. Updating them does not change real hospital inventory.</div><form class="formgrid" method="post"><label>Facility name<input name="name" value="{{ h.name }}" required></label><label>Facility type<select name="facility_type">{% for t in types %}<option {% if t==h.facility_type %}selected{% endif %}>{{ t }}</option>{% endfor %}</select></label><label>Taluka<input name="taluka" value="{{ h.taluka }}" required></label><label>Total beds · demo<input type="number" min="0" name="total_beds" value="{{ h.total_beds }}" required></label><label>Available beds · demo<input type="number" min="0" name="available_beds" value="{{ h.available_beds }}" required></label><label>Medicine stock · demo<input type="number" min="0" name="medicine_stock" value="{{ h.medicine_stock }}" required></label><label>Medicine alert threshold<input type="number" min="0" name="medicine_threshold" value="{{ h.medicine_threshold }}" required></label><label>Contact · unverified<input name="phone" value="{{ h.phone }}"></label><div><button class="btn">Save changes</button></div></form><p class="hint">Doctor and department entries remain demonstration content.</p></section>
'''

MEDICINES_PAGE = r'''
<div class="admin-head"><div><div class="admin-kicker">OFFICIALS PORTAL · INVENTORY</div><h1>Medicine inventory</h1><p class="muted">Manage named medicine stock entries for each facility.</p></div><a class="btn light" href="{{ url_for('officials') }}">← Dashboard</a></div>
<div class="admin-note"><b>Demo inventory:</b> Every medicine name and quantity shown here is illustrative sample data. This is not connected to real hospital pharmacies or live stock systems.</div>
<section class="panel admin-section"><h2>Add medicine stock entry</h2><form class="formgrid" method="post"><label>Facility<select name="facility_id" required>{% for f in facilities %}<option value="{{ f.id }}">{{ f.name }} — {{ f.taluka }}</option>{% endfor %}</select></label><label>Medicine name<input name="medicine_name" placeholder="e.g. Sample medicine" required></label><label>Quantity · demo<input type="number" min="0" name="quantity" value="0" required></label><label>Low-stock threshold<input type="number" min="0" name="low_stock_threshold" value="5" required></label><div style="align-self:end"><button class="btn">Add inventory item</button></div></form></section>
<section class="panel admin-section"><div class="admin-section-head"><div><h2>Inventory records</h2><div class="hint">{{ medicines|length }} medicine entries across facilities</div></div></div><div class="tablewrap"><table><thead><tr><th>Medicine</th><th>Facility</th><th>Quantity · demo</th><th>Threshold</th><th>Status</th><th>Actions</th></tr></thead><tbody>{% for m in medicines %}<tr><td><b>{{ m.medicine_name }}</b></td><td>{{ m.facility_name }}<br><span class="hint">{{ m.taluka }}</span></td><td colspan="2"><form class="stock-form" method="post" action="{{ url_for('update_medicine',mid=m.id) }}"><input aria-label="Quantity" type="number" min="0" name="quantity" value="{{ m.quantity }}"><input aria-label="Low stock threshold" type="number" min="0" name="low_stock_threshold" value="{{ m.low_stock_threshold }}"><button class="btn small">Save</button></form><span class="hint">Quantity / threshold</span></td><td>{% if m.quantity == 0 %}<span class="status-low">Out of stock</span>{% elif m.quantity <= m.low_stock_threshold %}<span class="status-low">Low stock</span>{% else %}<span class="status-ok">In stock</span>{% endif %}</td><td><form method="post" action="{{ url_for('delete_medicine',mid=m.id) }}" onsubmit="return confirm('Delete this medicine entry?')"><button class="btn small" style="background:#a83232">Delete</button></form></td></tr>{% else %}<tr><td colspan="6" class="empty">No medicine entries found.</td></tr>{% endfor %}</tbody></table></div></section>
'''


def connect():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute('PRAGMA foreign_keys=ON')
    return c


def init_db():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS facilities(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, facility_type TEXT NOT NULL,
            district TEXT NOT NULL DEFAULT 'Satara', taluka TEXT NOT NULL, total_beds INTEGER NOT NULL DEFAULT 0,
            available_beds INTEGER NOT NULL DEFAULT 0, staff_count INTEGER NOT NULL DEFAULT 0,
            medicine_stock INTEGER NOT NULL DEFAULT 0, case_count INTEGER NOT NULL DEFAULT 0,
            address TEXT NOT NULL DEFAULT 'Address not verified — sample listing',
            phone TEXT NOT NULL DEFAULT 'Not verified — sample listing',
            opening_hours TEXT NOT NULL DEFAULT 'Sample: 9:00 AM–5:00 PM',
            emergency TEXT NOT NULL DEFAULT 'Not verified — contact facility',
            medicine_status TEXT NOT NULL DEFAULT 'Sample: availability not verified',
            last_updated TEXT NOT NULL DEFAULT 'Sample data — not a live update',
            data_source TEXT NOT NULL DEFAULT 'Official PHC directory name; other details are sample data')''')
        c.execute('''CREATE TABLE IF NOT EXISTS departments(id INTEGER PRIMARY KEY AUTOINCREMENT, facility_id INTEGER NOT NULL, name TEXT NOT NULL, FOREIGN KEY(facility_id) REFERENCES facilities(id) ON DELETE CASCADE)''')
        c.execute('''CREATE TABLE IF NOT EXISTS doctors(id INTEGER PRIMARY KEY AUTOINCREMENT, facility_id INTEGER NOT NULL, name TEXT NOT NULL, specialization TEXT NOT NULL, department TEXT NOT NULL, timings TEXT NOT NULL, FOREIGN KEY(facility_id) REFERENCES facilities(id) ON DELETE CASCADE)''')
        c.execute('''CREATE TABLE IF NOT EXISTS admin_activity(id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL, details TEXT NOT NULL, username TEXT NOT NULL, created_at TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS app_settings(setting_key TEXT PRIMARY KEY, setting_value TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS medicines(
            id INTEGER PRIMARY KEY AUTOINCREMENT, facility_id INTEGER NOT NULL,
            medicine_name TEXT NOT NULL, quantity INTEGER NOT NULL DEFAULT 0,
            low_stock_threshold INTEGER NOT NULL DEFAULT 5, updated_at TEXT NOT NULL,
            FOREIGN KEY(facility_id) REFERENCES facilities(id) ON DELETE CASCADE)''')
        c.execute("INSERT OR IGNORE INTO app_settings(setting_key,setting_value) VALUES('bed_threshold','3')")
        columns = {row[1] for row in c.execute('PRAGMA table_info(facilities)').fetchall()}
        if 'medicine_threshold' not in columns:
            c.execute('ALTER TABLE facilities ADD COLUMN medicine_threshold INTEGER NOT NULL DEFAULT 10')
        if 'updated_at' not in columns:
            c.execute("ALTER TABLE facilities ADD COLUMN updated_at TEXT NOT NULL DEFAULT 'Not updated yet'")
        if c.execute('SELECT COUNT(*) FROM facilities').fetchone()[0] == 0:
            seed = [('Satara District Hospital','District Hospital','Satara',120,24),('Karad Rural Hospital','Rural Hospital','Karad',60,8),('Wai Rural Hospital','Rural Hospital','Wai',45,10),('Rural Hospital Koregaon','Rural Hospital','Koregaon',40,9),('Rural Hospital Phaltan','Rural Hospital','Phaltan',50,11),('Rural Hospital Dahiwadi','Rural Hospital','Man',35,7),('Rural Hospital Patan','Rural Hospital','Patan',40,8),('Rural Hospital Mahabaleshwar','Rural Hospital','Mahabaleshwar',30,6),('Rural Hospital Khandala','Rural Hospital','Khandala',30,5),('Rural Hospital Medha','Rural Hospital','Jawali',25,5)]
            for name,typ,taluka,total,avail in seed:
                c.execute('INSERT INTO facilities(name,facility_type,taluka,total_beds,available_beds,staff_count,medicine_stock,case_count) VALUES(?,?,?,?,?,?,?,?)',(name,typ,taluka,total,avail,20,50,10))
            for name,taluka in PHCS:
                c.execute('INSERT INTO facilities(name,facility_type,taluka,total_beds,available_beds,staff_count,medicine_stock,case_count) VALUES(?,?,?,?,?,?,?,?)',(name,'PHC',taluka,20,5,12,25,8))
        # Seed illustrative departments/doctors for every facility, clearly marked as sample in the UI.
        if c.execute('SELECT COUNT(*) FROM departments').fetchone()[0] == 0:
            for f in c.execute('SELECT id,facility_type FROM facilities').fetchall():
                dept_names = ['General Medicine','Maternal & Child Health','Immunization'] if f['facility_type']=='PHC' else ['General Medicine','Emergency','Maternity','Paediatrics']
                for d in dept_names:
                    c.execute('INSERT INTO departments(facility_id,name) VALUES(?,?)',(f['id'],d))
                c.execute('INSERT INTO doctors(facility_id,name,specialization,department,timings) VALUES(?,?,?,?,?)',(f['id'],'Sample Doctor A','General Physician','General Medicine','Sample: 9:00 AM–1:00 PM'))
                c.execute('INSERT INTO doctors(facility_id,name,specialization,department,timings) VALUES(?,?,?,?,?)',(f['id'],'Sample Doctor B','Medical Officer','Maternal & Child Health' if f['facility_type']=='PHC' else 'Emergency','Sample: 2:00 PM–5:00 PM'))
        if c.execute('SELECT COUNT(*) FROM medicines').fetchone()[0] == 0:
            sample_medicines = [('Paracetamol tablets (demo)', 30, 10), ('ORS sachets (demo)', 5, 8), ('Amoxicillin capsules (demo)', 3, 5)]
            for facility in c.execute('SELECT id FROM facilities').fetchall():
                for medicine_name, quantity, threshold in sample_medicines:
                    c.execute('INSERT INTO medicines(facility_id,medicine_name,quantity,low_stock_threshold,updated_at) VALUES(?,?,?,?,?)',
                              (facility['id'], medicine_name, quantity, threshold, 'Sample data — not live'))

def log_activity(action, details):
    with connect() as c:
        c.execute('INSERT INTO admin_activity(action,details,username,created_at) VALUES(?,?,?,?)',
                  (action, details[:240], session.get('username', ADMIN_USERNAME), datetime.now().strftime('%d %b %Y, %I:%M %p')))


def get_bed_threshold():
    with connect() as c:
        row = c.execute("SELECT setting_value FROM app_settings WHERE setting_key='bed_threshold'").fetchone()
    try:
        return max(0, int(row[0])) if row else 3
    except (TypeError, ValueError):
        return 3


def page(title, content, **context):
    return render_template_string(BASE, title=title, content=render_template_string(content, **context))


def officials_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login', next=request.path))
        return fn(*args, **kwargs)
    return wrapper


@app.route('/')
def home():
    q = request.args.get('q','').strip()
    typ = request.args.get('type','').strip()
    sql = 'SELECT * FROM facilities WHERE 1=1'
    args = []
    if q:
        sql += ' AND (name LIKE ? OR taluka LIKE ? OR district LIKE ?)'
        args += [f'%{q}%'] * 3
    if typ:
        sql += ' AND facility_type=?'; args.append(typ)
    sql += ' ORDER BY CASE facility_type WHEN "District Hospital" THEN 0 WHEN "Rural Hospital" THEN 1 ELSE 2 END, taluka, name'
    with connect() as c:
        facilities = c.execute(sql,args).fetchall()
        total = c.execute('SELECT COUNT(*) FROM facilities').fetchone()[0]
        types = [r[0] for r in c.execute('SELECT DISTINCT facility_type FROM facilities ORDER BY facility_type').fetchall()]
    return page('Find care', HOME, facilities=facilities, total=total, q=q, types=types, selected_type=typ)


@app.route('/facility/<int:hid>')
def facility_detail(hid):
    with connect() as c:
        h = c.execute('SELECT * FROM facilities WHERE id=?',(hid,)).fetchone()
        if not h: abort(404)
        departments = c.execute('SELECT name FROM departments WHERE facility_id=? ORDER BY name',(hid,)).fetchall()
        doctors = c.execute('SELECT * FROM doctors WHERE facility_id=? ORDER BY name',(hid,)).fetchall()
    services = ['OPD consultation','Basic health services','Preventive care'] if h['facility_type']=='PHC' else ['OPD consultation','Emergency care','Basic diagnostic services','Maternity care']
    return page(h['name'], DETAIL, h=h, departments=departments, doctors=doctors, services=services)


@app.route('/officials/login', methods=['GET','POST'])
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        if request.form.get('username') == ADMIN_USERNAME and request.form.get('password') == ADMIN_PASSWORD:
            session['logged_in'] = True
            session['username'] = ADMIN_USERNAME
            return redirect(url_for('officials'))
        flash('Incorrect username or password.', 'error')
    return page('Officials login', LOGIN)


@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return redirect(url_for('home'))


@app.route('/officials')
@officials_required
def officials():
    q = request.args.get('q', '').strip()
    typ = request.args.get('type', '').strip()
    sql = 'SELECT * FROM facilities WHERE 1=1'
    args = []
    if q:
        sql += ' AND (name LIKE ? OR taluka LIKE ? OR district LIKE ?)'
        args.extend([f'%{q}%'] * 3)
    if typ:
        sql += ' AND facility_type=?'
        args.append(typ)
    sql += ' ORDER BY taluka,name'
    bed_threshold = get_bed_threshold()
    with connect() as c:
        facilities = c.execute(sql, args).fetchall()
        summary = c.execute('SELECT COUNT(*) count,COALESCE(SUM(total_beds),0) total,COALESCE(SUM(available_beds),0) available,COALESCE(SUM(total_beds-available_beds),0) occupied,SUM(CASE WHEN facility_type="PHC" THEN 1 ELSE 0 END) phcs FROM facilities').fetchone()
        bed_alerts = c.execute('SELECT * FROM facilities WHERE available_beds<=? ORDER BY available_beds ASC LIMIT 20', (bed_threshold,)).fetchall()
        medicine_alerts = c.execute('SELECT m.*,f.name facility_name,f.taluka FROM medicines m JOIN facilities f ON f.id=m.facility_id WHERE m.quantity<=m.low_stock_threshold ORDER BY m.quantity ASC LIMIT 20').fetchall()
        activity = c.execute('SELECT * FROM admin_activity ORDER BY id DESC LIMIT 8').fetchall()
        types = [r[0] for r in c.execute('SELECT DISTINCT facility_type FROM facilities ORDER BY facility_type').fetchall()]
    return page('Officials dashboard', OFFICIALS, facilities=facilities, summary=summary,
                username=session.get('username','admin'), q=q, selected_type=typ, types=types,
                bed_threshold=bed_threshold, bed_alerts=bed_alerts, medicine_alerts=medicine_alerts, activity=activity)


def form_facility():
    name = request.form.get('name', '').strip()
    typ = request.form.get('facility_type', 'PHC').strip()
    taluka = request.form.get('taluka', '').strip()
    phone = request.form.get('phone', 'Not verified — sample listing').strip() or 'Not verified — sample listing'
    total = int(request.form.get('total_beds', '0'))
    avail = int(request.form.get('available_beds', '0'))
    stock = int(request.form.get('medicine_stock', '0'))
    threshold = int(request.form.get('medicine_threshold', '10'))
    if not name or not taluka or min(total, avail, stock, threshold) < 0 or avail > total:
        raise ValueError('Enter valid non-negative values. Available beds cannot exceed total beds.')
    return name, typ, taluka, total, avail, stock, threshold, phone


@app.route('/officials/add', methods=['POST'])
@officials_required
def add_facility():
    try:
        values = form_facility()
        with connect() as c:
            c.execute('INSERT INTO facilities(name,facility_type,taluka,total_beds,available_beds,medicine_stock,medicine_threshold,phone,updated_at) VALUES(?,?,?,?,?,?,?,?,?)',values[:7] + (values[7], datetime.now().strftime('%d %b %Y, %I:%M %p')))
            hid = c.execute('SELECT last_insert_rowid()').fetchone()[0]
            for d in ['General Medicine','Maternal & Child Health','Immunization']:
                c.execute('INSERT INTO departments(facility_id,name) VALUES(?,?)',(hid,d))
            c.execute('INSERT INTO doctors(facility_id,name,specialization,department,timings) VALUES(?,?,?,?,?)',(hid,'Sample Doctor','General Physician','General Medicine','Sample timings — verify locally'))
        flash('Facility added. Resource values are demo data until independently verified.')
        log_activity('Facility added', values[0] + ' · ' + values[2])
    except (ValueError, TypeError):
        flash('Please enter valid details. Available beds must not exceed total beds.','error')
    return redirect(url_for('officials'))


@app.route('/officials/edit/<int:hid>', methods=['GET','POST'])
@officials_required
def edit_facility(hid):
    with connect() as c:
        h = c.execute('SELECT * FROM facilities WHERE id=?',(hid,)).fetchone()
        if not h: abort(404)
        if request.method == 'POST':
            try:
                values = form_facility()
                c.execute('UPDATE facilities SET name=?,facility_type=?,taluka=?,total_beds=?,available_beds=?,medicine_stock=?,medicine_threshold=?,phone=?,updated_at=? WHERE id=?',values[:7] + (values[7], datetime.now().strftime('%d %b %Y, %I:%M %p'), hid))
                flash('Facility updated. Resource values remain demo data.')
                c.execute('INSERT INTO admin_activity(action,details,username,created_at) VALUES(?,?,?,?)', ('Facility updated', values[0] + ' · ' + values[2], session.get('username', ADMIN_USERNAME), datetime.now().strftime('%d %b %Y, %I:%M %p')))
                return redirect(url_for('officials'))
            except (ValueError, TypeError):
                flash('Please enter valid details. Available beds must not exceed total beds.','error')
    types = ['PHC','District Hospital','Sub-District Hospital','Rural Hospital','Rural/Cottage Hospital']
    return page('Edit facility', EDIT, h=h, types=types)


@app.route('/officials/delete/<int:hid>', methods=['POST'])
@officials_required
def delete_facility(hid):
    with connect() as c:
        row = c.execute('SELECT name,taluka FROM facilities WHERE id=?', (hid,)).fetchone()
        c.execute('DELETE FROM facilities WHERE id=?',(hid,))
    if row:
        log_activity('Facility deleted', row['name'] + ' · ' + row['taluka'])
    flash('Facility deleted.')
    return redirect(url_for('officials'))


@app.route('/officials/stock/<int:hid>', methods=['POST'])
@officials_required
def update_stock(hid):
    try:
        stock = int(request.form.get('medicine_stock', '0'))
        threshold = int(request.form.get('medicine_threshold', '10'))
        if stock < 0 or threshold < 0:
            raise ValueError
        with connect() as c:
            row = c.execute('SELECT name FROM facilities WHERE id=?', (hid,)).fetchone()
            if not row:
                abort(404)
            c.execute('UPDATE facilities SET medicine_stock=?,medicine_threshold=?,updated_at=? WHERE id=?',
                      (stock, threshold, datetime.now().strftime('%d %b %Y, %I:%M %p'), hid))
        log_activity('Medicine stock updated', row['name'] + ' · stock ' + str(stock) + ', threshold ' + str(threshold) + ' (demo)')
        flash('Medicine stock and alert threshold updated. Values are demo data.')
    except (TypeError, ValueError):
        flash('Stock and threshold must be non-negative whole numbers.', 'error')
    return redirect(url_for('officials'))


@app.route('/officials/settings', methods=['POST'])
@officials_required
def update_settings():
    try:
        threshold = int(request.form.get('bed_threshold', '3'))
        if threshold < 0:
            raise ValueError
        with connect() as c:
            c.execute("INSERT INTO app_settings(setting_key,setting_value) VALUES('bed_threshold',?) ON CONFLICT(setting_key) DO UPDATE SET setting_value=excluded.setting_value", (str(threshold),))
        log_activity('Alert threshold changed', 'Bed availability warning set to ' + str(threshold) + ' beds (demo)')
        flash('Bed alert threshold saved.')
    except (TypeError, ValueError):
        flash('Enter a non-negative whole number for the bed threshold.', 'error')
    return redirect(url_for('officials'))


@app.route('/officials/medicines', methods=['GET', 'POST'])
@officials_required
def medicine_inventory():
    if request.method == 'POST':
        try:
            facility_id = int(request.form.get('facility_id', '0'))
            medicine_name = request.form.get('medicine_name', '').strip()
            quantity = int(request.form.get('quantity', '0'))
            threshold = int(request.form.get('low_stock_threshold', '5'))
            if not medicine_name or min(facility_id, quantity, threshold) < 0:
                raise ValueError
            with connect() as c:
                facility = c.execute('SELECT name FROM facilities WHERE id=?', (facility_id,)).fetchone()
                if not facility:
                    raise ValueError
                c.execute('INSERT INTO medicines(facility_id,medicine_name,quantity,low_stock_threshold,updated_at) VALUES(?,?,?,?,?)',
                          (facility_id, medicine_name, quantity, threshold, datetime.now().strftime('%d %b %Y, %I:%M %p')))
            log_activity('Medicine entry added', medicine_name + ' · ' + facility['name'] + ' (demo)')
            flash('Medicine inventory entry added. Values are demo data.')
        except (TypeError, ValueError):
            flash('Select a facility and enter valid non-negative values.', 'error')
        return redirect(url_for('medicine_inventory'))
    with connect() as c:
        facilities = c.execute('SELECT id,name,taluka FROM facilities ORDER BY name').fetchall()
        medicines = c.execute('SELECT m.*,f.name facility_name,f.taluka FROM medicines m JOIN facilities f ON f.id=m.facility_id ORDER BY f.name,m.medicine_name').fetchall()
    return page('Medicine inventory', MEDICINES_PAGE, facilities=facilities, medicines=medicines)


@app.route('/officials/medicines/update/<int:mid>', methods=['POST'])
@officials_required
def update_medicine(mid):
    try:
        quantity = int(request.form.get('quantity', '0'))
        threshold = int(request.form.get('low_stock_threshold', '5'))
        if min(quantity, threshold) < 0:
            raise ValueError
        with connect() as c:
            medicine = c.execute('SELECT medicine_name FROM medicines WHERE id=?', (mid,)).fetchone()
            if not medicine:
                abort(404)
            c.execute('UPDATE medicines SET quantity=?,low_stock_threshold=?,updated_at=? WHERE id=?',
                      (quantity, threshold, datetime.now().strftime('%d %b %Y, %I:%M %p'), mid))
        log_activity('Medicine quantity updated', medicine['medicine_name'] + ' · ' + str(quantity) + ' units (demo)')
        flash('Medicine quantity and threshold updated.')
    except (TypeError, ValueError):
        flash('Quantity and threshold must be non-negative whole numbers.', 'error')
    return redirect(url_for('medicine_inventory'))


@app.route('/officials/medicines/delete/<int:mid>', methods=['POST'])
@officials_required
def delete_medicine(mid):
    with connect() as c:
        medicine = c.execute('SELECT medicine_name FROM medicines WHERE id=?', (mid,)).fetchone()
        c.execute('DELETE FROM medicines WHERE id=?', (mid,))
    if medicine:
        log_activity('Medicine entry deleted', medicine['medicine_name'])
        flash('Medicine inventory entry deleted.')
    return redirect(url_for('medicine_inventory'))


@app.errorhandler(404)
def not_found(_):
    return page('Not found', '<section class="panel"><h1>Facility not found</h1><p>The requested facility may have been removed.</p><a class="btn" href="{{ url_for(\'home\') }}">Back to directory</a></section>'), 404


with app.app_context():
    init_db()

if __name__ == '__main__':
    app.run(debug=True)
