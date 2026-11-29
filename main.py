from tensorflow.keras.models import load_model
import numpy as np
from werkzeug.security import generate_password_hash, check_password_hash
from PIL import Image
import sqlite3
try:
    model = load_model("model.h5")
except:
    model = None
from flask import Flask,render_template_string,request,redirect,session
import pandas as pd,requests,random
import os
app=Flask(__name__)
app.secret_key="key"
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SECURE'] = False 
base="""
<style>
body{margin:0;font-family:-apple-system;background:#020617;color:white}
.bg{position:fixed;width:100%;height:100%;background:url('https://images.unsplash.com/photo-1500382017468-9049fed747ef');background-size:cover;z-index:-2}
.overlay{position:fixed;width:100%;height:100%;background:rgba(0,0,0,.7);z-index:-1}
.container{display:flex;justify-content:center;align-items:center;height:100vh}
.glass{width:380px;padding:40px;border-radius:20px;background:rgba(255,255,255,.05);backdrop-filter:blur(20px);border:1px solid rgba(0,255,150,.3);box-shadow:0 0 30px rgba(0,255,150,.2)}
h1{text-align:center;margin-bottom:10px}
p{text-align:center;opacity:.7}
input{width:100%;padding:14px;margin:12px 0;border-radius:12px;border:none;background:rgba(255,255,255,.08);color:white}
button{width:100%;padding:14px;border-radius:20px;border:none;background:linear-gradient(90deg,#22c55e,#16a34a);color:white;font-size:16px;cursor:pointer;box-shadow:0 0 20px rgba(34,197,94,.5)}
a{color:#22c55e;text-decoration:none}
.footer{text-align:center;margin-top:15px;font-size:14px}
.glow{
animation:glow 2s infinite alternate;
}
@keyframes glow{
0%{box-shadow:0 0 10px #22c55e;}
100%{box-shadow:0 0 25px #22c55e;}
}
</style>
"""
def preprocess(img):
    img = img.resize((224,224))
    img = np.array(img)/255.0
    img = img.reshape(1,224,224,3)
    return img
def get_db():
    return sqlite3.connect("users.db")
def wrapper(content):
    return render_template_string(base+"<div class='bg'></div><div class='overlay'></div><div class='container'>"+content+"</div>")
def weather(city="Kalaburagi"):
    try:
        data=requests.get(f"https://wttr.in/{city}?format=j1",timeout=3).json()
        temp=int(data["current_condition"][0]["temp_C"])
        weather=data["current_condition"][0]["weatherDesc"][0]["value"]
        rain=int(float(data["current_condition"][0]["precipMM"]))
        moisture=min(100,50+rain*2)
        return temp,weather,rain,moisture
    except:
        return 0,"No Data",0,50
def crop_ai(n,p,k,rain,temp):
    try:
        rain = int(rain)
        temp = int(temp)
        n = int(n)
        p = int(p)
        k = int(k)
    except:
        return "No Data"

    # Advanced logic
    if rain > 200 and temp > 20:
        return "Rice 🌾"
    elif 150 < rain <= 200 and temp > 25:
        return "Sugarcane 🍬"
    elif temp > 30 and rain < 100:
        return "Cotton 🌿"
    elif p > 50 and temp < 30:
        return "Maize 🌽"
    elif rain < 50 and temp < 25:
        return "Wheat 🌾"
    elif n > 70:
        return "Millets 🌱"
    else:
        return "Try Mixed Cropping 🌿"
base_style="""<style>
body{margin:0;font-family:-apple-system;background:#0b0f14;color:white;overflow:hidden}
.bg{position:fixed;width:100%;height:100%;background:url('https://images.unsplash.com/photo-1500382017468-9049fed747ef');background-size:cover;z-index:-2}
.overlay{position:fixed;width:100%;height:100%;background:rgba(0,0,0,.6);z-index:-1}
.leaf{position:absolute;width:20px;height:20px;background:rgba(0,255,150,.6);border-radius:50%;animation:fall linear infinite}
@keyframes fall{0%{transform:translateY(-100px) translateX(0)}100%{transform:translateY(100vh) translateX(100px)}}
.glass{background:rgba(255,255,255,.08);backdrop-filter:blur(20px);padding:40px;border-radius:20px;width:340px;margin:auto;text-align:center;margin-top:10vh}
input{width:100%;padding:12px;margin:10px 0;border:none;border-radius:10px;background:rgba(255,255,255,.1);color:white}
button{padding:12px 20px;border:none;border-radius:10px;background:white;color:black;cursor:pointer}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:20px}
.card{background:rgba(255,255,255,.06);padding:20px;border-radius:20px;backdrop-filter:blur(15px)}
</style>"""
def bg_anim():
    leaves="".join([f"<div class='leaf' style='left:{random.randint(0,100)}%;animation-duration:{random.randint(5,15)}s'></div>" for _ in range(25)])
    return f"<div class='bg'></div><div class='overlay'></div>{leaves}"
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        village TEXT,
        land TEXT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)
    conn.commit()
    conn.close()
init_db()
@app.route("/")
@app.route("/")
def home():
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
body{margin:0;font-family:-apple-system;background:#020617;color:white;overflow-x:hidden}
.bg{
position:fixed;
width:100%;
height:100%;
background:radial-gradient(circle at 20% 20%,rgba(34,197,94,.3),transparent),
radial-gradient(circle at 80% 30%,rgba(16,185,129,.2),transparent),
url('https://images.unsplash.com/photo-1500382017468-9049fed747ef');
background-size:cover;
z-index:-2;
filter:brightness(.6)
}
.overlay{position:fixed;width:100%;height:100%;background:rgba(0,0,0,.6);z-index:-1}

.nav{
position:fixed;
top:20px;
left:50%;
transform:translateX(-50%);
width:90%;
display:flex;
justify-content:space-between;
align-items:center;
padding:15px 30px;
border-radius:20px;
background:rgba(255,255,255,.05);
backdrop-filter:blur(20px);
border:1px solid rgba(255,255,255,.1)
}

.nav a{color:white;text-decoration:none;margin:0 15px}

.auth button{
padding:10px 20px;
border-radius:20px;
border:none;
margin-left:10px;
cursor:pointer
}

.login{background:transparent;color:white;border:1px solid rgba(255,255,255,.3)}
.signup{background:linear-gradient(90deg,#22c55e,#16a34a);color:white}

.hero{
height:100vh;
display:flex;
align-items:center;
justify-content:space-between;
padding:0 80px
}

.left{
max-width:600px
}

.left h1{
font-size:60px;
line-height:1.1;
margin-bottom:20px
}

.left span{color:#22c55e}

.left p{
opacity:.8;
margin-bottom:30px
}

.btn{
padding:14px 28px;
border-radius:30px;
border:none;
margin-right:10px;
cursor:pointer;
font-size:16px
}

.primary{background:linear-gradient(90deg,#22c55e,#16a34a);color:white}
.secondary{background:transparent;color:white;border:1px solid rgba(255,255,255,.3)}

.cards{
position:absolute;
bottom:40px;
left:50%;
transform:translateX(-50%);
width:90%;
display:grid;
grid-template-columns:repeat(auto-fit,minmax(220px,1fr));
gap:20px
}

.card{
background:rgba(255,255,255,.05);
padding:20px;
border-radius:20px;
backdrop-filter:blur(20px);
border:1px solid rgba(255,255,255,.08);
transition:.3s
}

.card:hover{transform:translateY(-5px)}

@media(max-width:900px){
.hero{flex-direction:column;text-align:center;padding:100px 20px}
.left h1{font-size:40px}
}
</style>
</head>

<body>

<div class="bg"></div>
<div class="overlay"></div>

<div class="nav">
<div><b>AGROSMART AI</b></div>
<div>
<a>Home</a>
<a>Features</a>
<a>Contact</a>
</div>
<div class="auth">
<a href="/login"><button class="login">Login</button></a>
<a href="/signup"><button class="signup">Sign Up</button></a>
</div>
</div>

<div class="hero">
<div class="left">
<h1>Smart Farming<br><span>Powered by AI</span></h1>
<p>Intelligent Crop Management & Precision Farming System</p>

<a href="/login"><button class="btn primary">Get Started</button></a>
<a href="https://youtu.be/Yk8nxegRrbM?si=qmov-IyB_EBY7eV3+--"><button class="btn secondary">Live Demo</button></a>
</div>
</div>

<div class="cards">
<div class="card">🌱 Crop Recommendation</div>
<div class="card">☁️ Weather Forecast</div>
<div class="card">📍 GPS Monitoring</div>
<div class="card">🧠 AI Disease Detection</div>
</div>

</body>
</html>
""")
@app.route("/login",methods=["GET","POST"])
def login():
    error=""

    if request.method=="POST":
        u=request.form.get("Username","").strip()
        p=request.form.get("Password","").strip()

        if not u or not p:
            error=" Enter all details"
        else:
            conn=sqlite3.connect("users.db")
            c=conn.cursor()

            c.execute("SELECT * FROM users WHERE username=?",(u,))
            user=c.fetchone()
            conn.close()

            if not user:
                error=" User not found"
            else:
                if check_password_hash(user[5],p):
                    session["u"]=u
                    return redirect("/dashboard")
                else:
                    error=" Wrong password"

    from datetime import datetime
    now=datetime.now().strftime('%d %B %Y | %I:%M %p')

    return wrapper(f"""
    <div class='glass glow'>
    <h1>AGROSMART AI</h1>
    <p>{now}</p>

    <form method=post>
    <input name=Username placeholder='Username'>
    <input name=Password type=password placeholder='Password'>
    <button>Login</button>
    </form>

    <p style='color:red'>{error}</p>

    <div class='footer'>
    <a href='/signup'>Create Account</a>
    </div>
    </div>
    """)
@app.route("/signup",methods=["GET","POST"])
def signup():
    error=""

    if request.method=="POST":
        name=request.form.get("Name","").strip()
        village=request.form.get("Village","").strip()
        land=request.form.get("Land","").strip()
        user=request.form.get("Username","").strip()
        pwd=request.form.get("Password","").strip()

        if not all([name,village,land,user,pwd]):
            error=" Fill all fields"
        else:
            conn=sqlite3.connect("users.db")
            c=conn.cursor()

            hashed_pwd = generate_password_hash(pwd)

            try:
                c.execute("INSERT INTO users(name,village,land,username,password) VALUES(?,?,?,?,?)",
                          (name,village,land,user,hashed_pwd))
                conn.commit()
                conn.close()
                return redirect("/login")
            except:
                error=" User already exists"
                conn.close()

    from datetime import datetime
    now=datetime.now().strftime('%d %B %Y | %I:%M %p')

    return wrapper(f"""
    <div class='glass glow'>
    <h1>AGROSMART AI</h1>
    <p>{now}</p>

    <form method=post>
    <input name=Name placeholder='Name'>
    <input name=Village placeholder='Village'>
    <input name=Land placeholder='Land (Acres)'>
    <input name=Username placeholder='Phone / Username'>
    <input name=Password placeholder='Password'>
    <button>Register</button>
    </form>

    <p style='color:red'>{error}</p>

    <div class='footer'>
    Already have an account? <a href='/login'>Login</a>
    </div>
    </div>
    """)
@app.route("/forgot")
def forgot():
    return wrapper("""
    <div class='glass glow'>
    <h2>Reset Password</h2>
    <p>Contact admin or re-register</p>
    <a href='/signup'><button>Create New Account</button></a>
    </div>
    """)
@app.route("/admin")
def admin():
    if "u" not in session or session["u"]!="admin":
        return redirect("/login")

    conn=sqlite3.connect("users.db")
    c=conn.cursor()
    c.execute("SELECT name,village,land,username FROM users")
    users=c.fetchall()
    conn.close()

    rows=""
    for u in users:
        rows+=f"""
        <tr>
        <td>{u[0]}</td>
        <td>{u[1]}</td>
        <td>{u[2]}</td>
        <td>{u[3]}</td>
        <td><a href='/delete/{u[3]}'>Delete</a></td>
        </tr>
        """

    return f"""
    <html>
    <body style='background:#020617;color:white;font-family:sans-serif'>
    <h1 style='text-align:center'>ADMIN PANEL</h1>

    <table border=1 style='margin:auto;padding:10px'>
    <tr>
    <th>Name</th>
    <th>Village</th>
    <th>Land</th>
    <th>Username</th>
    <th>Action</th>
    </tr>
    {rows}
    </table>

    <div style='text-align:center;margin-top:20px'>
    <a href='/dashboard'>Back</a>
    </div>

    </body>
    </html>
    """
@app.route("/dashboard")
def dashboard():
    if "u" not in session:
        return redirect("/login")

    try:
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT name,village,land FROM users WHERE username=?", (session["u"],))
        user = c.fetchone()
        conn.close()

        name = user[0] if user else "Farmer"
        village = user[1] if user else "-"
        land = user[2] if user else "-"

        t, w, r, m = weather()
        crop = crop_ai(60,45,55,r,t)

    except Exception as e:
        return f"<h1>Error: {str(e)}</h1>"

    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<style>
body{margin:0;font-family:-apple-system;background:#020617;color:white}
.bg{position:fixed;width:100%;height:100%;background:url('https://images.unsplash.com/photo-1500382017468-9049fed747ef');background-size:cover;filter:brightness(.5);z-index:-2}
.overlay{position:fixed;width:100%;height:100%;background:rgba(0,0,0,.6);z-index:-1}

.sidebar{position:fixed;left:0;top:0;height:100%;width:90px;background:rgba(255,255,255,.05);backdrop-filter:blur(20px);display:flex;flex-direction:column;align-items:center;padding-top:20px}
.sidebar a{color:white;text-decoration:none;margin:18px 0;font-size:12px;text-align:center}

.main{margin-left:100px;padding:20px}

.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:20px}

.card{background:rgba(255,255,255,.05);padding:20px;border-radius:20px;backdrop-filter:blur(20px);border:1px solid rgba(0,255,150,.2)}

.big{grid-column:span 2}
.map{height:260px;border-radius:20px;overflow:hidden}

button{padding:10px 18px;border:none;border-radius:20px;background:linear-gradient(90deg,#22c55e,#16a34a);color:white;cursor:pointer}
</style>
</head>

<body>

<div class="bg"></div>
<div class="overlay"></div>

<div class="sidebar">
<a>🏠<br>Home</a>
<a>🌱<br>Crop</a>
<a>🗺<br>Map</a>
<a>📊<br>Stats</a>
<a href="/logout">🚪<br>Exit</a>
</div>

<div class="main">

<h2>AGROSMART AI 👨‍🌾 {{name}}</h2>

<div class="grid">

<div class="card">
<h3>🌦 Weather</h3>
<h1>{{t}}°C</h1>
<p>{{w}}</p>
</div>

<div class="card">
<h3>💧 Moisture</h3>
<h1>{{m}}%</h1>
<p>Rain: {{r}}</p>
</div>

<div class="card">
<h3>🌱 Soil</h3>
<h1>Good</h1>
</div>

<div class="card big">
<h3>🤖 AI Crop Recommendation</h3>
<h2 id="crop">{{crop}}</h2>
<button onclick="refreshCrop()">Recommend Again</button>
</div>

<div class="card map">
<div id="map"></div>
</div>

<div class="card">
<h3>👤 Your Farm</h3>
<p>Name: {{name}}</p>
<p>Village: {{village}}</p>
<p>Land: {{land}} acres</p>
</div>

</div>

<div style="text-align:center;margin-top:30px">
<form action="/detect" method="post" enctype="multipart/form-data">
<input type="file" name="image">
<br><br>
<button>📸 Detect Disease</button>
</form>
</div>

</div>

<!-- CHATBOT -->
<div id="chatbox" style="position:fixed;bottom:80px;right:20px;width:300px;height:400px;background:rgba(255,255,255,.05);backdrop-filter:blur(20px);border-radius:20px;padding:15px;display:none;flex-direction:column;">

<div style="display:flex;justify-content:space-between">
<span>🤖 AgroBot</span>
<span onclick="toggleChat()" style="cursor:pointer">❌</span>
</div>

<div id="messages" style="flex:1;overflow-y:auto;font-size:14px"></div>

<input id="msg" placeholder="Ask something..."
style="width:100%;padding:10px;border:none;border-radius:10px;margin-top:10px;background:rgba(255,255,255,.1);color:white">

<button onclick="sendMsg()" style="margin-top:8px;width:100%">Send</button>
</div>

<button onclick="toggleChat()" style="position:fixed;bottom:20px;right:20px">💬</button>

<script>
function toggleChat(){
let box=document.getElementById("chatbox");
box.style.display=box.style.display==="flex"?"none":"flex";
box.style.flexDirection="column";
}

function sendMsg(){
let msg=document.getElementById("msg").value;

fetch("/chat",{
method:"POST",
headers:{"Content-Type":"application/x-www-form-urlencoded"},
body:"msg="+msg
})
.then(res=>res.text())
.then(data=>{
let messages=document.getElementById("messages");

messages.innerHTML+="<div>👨‍🌾 "+msg+"</div>";
messages.innerHTML+="<div style='color:#22c55e'>🤖 "+data+"</div><br>";

messages.scrollTop=messages.scrollHeight;
document.getElementById("msg").value="";
});
}

function refreshCrop(){
let crops=["Rice 🌾","Wheat 🌾","Cotton 🌿","Maize 🌽","Sugarcane 🍬"];
document.getElementById("crop").innerText=crops[Math.floor(Math.random()*crops.length)];
}

navigator.geolocation.getCurrentPosition(
function(pos){
let lat=pos.coords.latitude;
let lon=pos.coords.longitude;

document.getElementById("map").innerHTML =
"<iframe width='100%' height='100%' src='https://maps.google.com/maps?q="+lat+","+lon+"&z=15&output=embed'></iframe>";
},
function(){
document.getElementById("map").innerHTML =
"<iframe width='100%' height='100%' src='https://maps.google.com/maps?q=17.3297,76.8343&z=13&output=embed'></iframe>";
}
);
</script>

</body>
</html>
""", name=name, village=village, land=land, t=t, w=w, r=r, m=m, crop=crop)
@app.route("/chat", methods=["POST"])
def chat():
    msg = request.form.get("msg","").lower()

    responses = {
        "weather": [
            "Weather affects crop growth. Monitor rainfall and temperature regularly.",
            "If temperature is high, increase irrigation.",
            "Rainy weather is suitable for rice and sugarcane."
        ],
        "soil": [
            "Good soil should have balanced NPK nutrients.",
            "Test soil every season for better yield.",
            "Loamy soil is best for most crops."
        ],
        "fertilizer": [
            "Use NPK fertilizer for balanced crop growth.",
            "Urea provides nitrogen for leaf growth.",
            "DAP fertilizer helps root development."
        ],
        "crop": [
            "Rice grows well in high rainfall areas.",
            "Wheat grows well in low rainfall and cool weather.",
            "Cotton needs warm temperature.",
            "Maize grows in moderate climate."
        ],
        "disease": [
            "Upload crop leaf image to detect disease.",
            "Leaf spots usually indicate fungal infection.",
            "Yellow leaves may indicate nitrogen deficiency."
        ],
        "water": [
            "Maintain soil moisture between 50-70%.",
            "Overwatering can damage roots.",
            "Drip irrigation saves water."
        ],
        "yield": [
            "Yield depends on soil, water, fertilizer and weather.",
            "Use good quality seeds for higher yield.",
            "Apply fertilizer in correct quantity."
        ],
        "market": [
            "Check market prices before selling crops.",
            "Store crops if price is low.",
            "Sell when demand is high."
        ]
    }

    import random

    for key in responses:
        if key in msg:
            return random.choice(responses[key])

    # AI style dynamic answer
    if "how" in msg:
        return "To improve farming results, focus on soil health, irrigation, fertilizer and weather monitoring."

    if "why" in msg:
        return "This happens due to weather conditions, soil nutrients or water management."

    if "when" in msg:
        return "It depends on season, soil condition and crop type."

    if "which" in msg:
        return "It depends on rainfall, temperature and soil nutrients."

    return "I am Agro AI Assistant. Ask me about crops, soil, fertilizer, weather, irrigation, yield or disease."
@app.route("/detect", methods=["POST"])
def detect():
    if model is None:
        return "<h2>Model not loaded</h2><a href='/dashboard'>Back</a>"

    file = request.files.get("image")
    if not file:
        return "<h2>No image uploaded</h2><a href='/dashboard'>Back</a>"

    import random, requests

    img_pil = Image.open(file).convert("RGB")
    img = preprocess(img_pil)
    pred = model.predict(img)
    confidence = float(np.max(pred))
    index = int(np.argmax(pred))

    classes = [
        "Apple Scab","Black Rot","Cedar Apple Rust","Healthy",
        "Corn Gray Leaf Spot","Corn Common Rust","Corn Healthy",
        "Potato Early Blight","Potato Late Blight","Potato Healthy",
        "Tomato Bacterial Spot","Tomato Early Blight","Tomato Late Blight",
        "Tomato Leaf Mold","Tomato Septoria Leaf Spot","Tomato Spider Mites",
        "Tomato Target Spot","Tomato Mosaic Virus","Tomato Yellow Leaf Curl",
        "Tomato Healthy"
    ]

    if confidence < 0.60:
        disease = "Not Sure"
    else:
        disease = classes[index]

    confidence = round(confidence * 100, 2)

    if "Tomato" in disease:
        crop = "Tomato"
    elif "Potato" in disease:
        crop = "Potato"
    elif "Corn" in disease:
        crop = "Corn"
    elif "Apple" in disease:
        crop = "Apple"
    else:
        crop = "Unknown"

    t, w, r, m = weather()

    yield_pred = random.randint(1500, 4000)
    price = random.randint(20, 80)
    water_need = random.randint(30, 80)
    fertilizer = random.choice(["NPK","Urea","DAP","Organic Compost"])

    try:
        api_url = f"http://NY7idcYPZliu2wjfpTddRLRv82XAv1SAx07Mi5dPNrAxcp9HeD/{crop}"
        res = requests.get(api_url, timeout=3).json()
        crop_info = res.get("info","No info")
    except:
        crop_info = "Crop info not available"

    particles = ""
    for _ in range(60):
        particles += f"<div class='particle' style='left:{random.randint(0,100)}%;top:{random.randint(0,100)}%'></div>"

    return f"""
    <html>
    <head>
    <style>
    body {{
        margin:0;
        font-family:-apple-system;
        background:#020617;
        color:white;
        overflow:auto;
    }}

    .bg {{
        position:fixed;
        width:100%;
        height:100%;
        background:url('https://images.unsplash.com/photo-1500382017468-9049fed747ef');
        background-size:cover;
        filter:brightness(.35);
        z-index:-2;
    }}

    .overlay {{
        position:fixed;
        width:100%;
        height:100%;
        background:rgba(0,0,0,.7);
        z-index:-1;
    }}

    .particle {{
        position:fixed;
        width:3px;
        height:3px;
        background:#22c55e;
        border-radius:50%;
        animation:float 12s linear infinite;
    }}

    @keyframes float {{
        0% {{ transform:translateY(0); }}
        100% {{ transform:translateY(-120vh); }}
    }}

    .sidebar {{
        position:fixed;
        left:0;
        top:0;
        height:100%;
        width:90px;
        background:rgba(255,255,255,.05);
        backdrop-filter:blur(20px);
        display:flex;
        flex-direction:column;
        align-items:center;
        padding-top:20px;
    }}

    .sidebar a {{
        color:white;
        text-decoration:none;
        margin:18px 0;
        font-size:12px;
        text-align:center;
    }}

    .main {{
        margin-left:100px;
        padding:30px;
        min-height:120vh;
    }}

    .title {{
        text-align:center;
        font-size:32px;
        margin-bottom:20px;
    }}

    .grid {{
        display:grid;
        grid-template-columns:repeat(3,1fr);
        gap:20px;
    }}

    .card {{
        background:rgba(255,255,255,.05);
        padding:20px;
        border-radius:20px;
        backdrop-filter:blur(20px);
        border:1px solid rgba(0,255,150,.3);
        box-shadow:0 0 25px rgba(34,197,94,.2);
    }}

    .big {{ grid-column:span 2; }}

    .progress {{
        width:100%;
        height:10px;
        background:rgba(255,255,255,.1);
        border-radius:20px;
        margin-top:10px;
    }}

    .progress div {{
        height:10px;
        background:#22c55e;
        border-radius:20px;
        width:{water_need}%;
    }}

    button {{
        padding:10px 18px;
        border:none;
        border-radius:20px;
        background:#22c55e;
        color:white;
        cursor:pointer;
    }}

    .topbar {{
        display:flex;
        justify-content:space-between;
        margin-bottom:20px;
    }}

    .profile {{
        background:rgba(255,255,255,.05);
        padding:10px 15px;
        border-radius:20px;
    }}
    </style>
    </head>

    <body>
    <div class="bg"></div>
    <div class="overlay"></div>
    {particles}

    <div class="sidebar">
    <a>🏠<br>Dashboard</a>
    <a>🌱<br>Crop</a>
    <a>🗺<br>Map</a>
    <a>📊<br>Analytics</a>
    <a>ℹ️<br>About</a>
    </div>

    <div class="main">

    <div class="topbar">
    <div class="title">🌾 Agro AI Smart Report</div>
    <div class="profile">👨‍🌾 {session.get("u","Farmer")}</div>
    </div>

    <div class="grid">

    <div class="card big">
    <h2>🌱 Crop</h2>
    <h1>{crop}</h1>
    <div class="progress"><div></div></div>
    </div>

    <div class="card">
    <h2>☀️ Weather</h2>
    <h1>{t}°C</h1>
    <p>{w}</p>
    </div>

    <div class="card">
    <h2>📈 Yield Prediction</h2>
    <h1>{yield_pred} kg/hectare</h1>
    </div>

    <div class="card">
    <h2>💧 Water Need</h2>
    <h1>{water_need}%</h1>
    </div>

    <div class="card">
    <h2>🧪 Fertilizer</h2>
    <h1>{fertilizer}</h1>
    </div>

    <div class="card big">
    <h2>📚 Crop Info</h2>
    <p>{crop_info}</p>
    </div>

    <div class="card">
    <h2>🦠 Disease</h2>
    <h3>{disease}</h3>
    <p>Confidence: {confidence}%</p>
    </div>

    <div class="card">
    <h2>💰 Market Price</h2>
    <h1>₹ {price}/kg</h1>
    </div>

    </div>

    <div style="margin-top:40px">
    <a href="/dashboard"><button>⬅ Back to Dashboard</button></a>
    </div>

    </div>
    </body>
    </html>
    """
@app.route("/profile",methods=["GET","POST"])
def profile():
    if "u" not in session:
        return redirect("/login")

    conn=sqlite3.connect("users.db")
    c=conn.cursor()

    if request.method=="POST":
        name=request.form.get("name")
        village=request.form.get("village")
        land=request.form.get("land")

        c.execute("UPDATE users SET name=?,village=?,land=? WHERE username=?",
                  (name,village,land,session["u"]))
        conn.commit()

    c.execute("SELECT name,village,land,username FROM users WHERE username=?",(session["u"],))
    user=c.fetchone()
    conn.close()

    return f"""
    <html>
    <body style='background:#020617;color:white;text-align:center;font-family:sans-serif'>

    <h1>👤 Profile</h1>

    <form method="post">
    <input name="name" value="{user[0]}" placeholder="Name"><br><br>
    <input name="village" value="{user[1]}" placeholder="Village"><br><br>
    <input name="land" value="{user[2]}" placeholder="Land"><br><br>
    <button>Update</button>
    </form>

    <br>
    <a href="/dashboard">Back</a>

    </body>
    </html>
    """
@app.route("/delete/<username>")
def delete(username):
    if "u" not in session or session["u"]!="admin":
        return redirect("/login")

    conn=sqlite3.connect("users.db")
    c=conn.cursor()
    c.execute("DELETE FROM users WHERE username=?",(username,))
    conn.commit()
    conn.close()

    return redirect("/admin")
@app.route("/crop",methods=["POST"])
def crop():
    c=crop_ai(int(request.form["n"]),45,55,int(request.form["r"]),25)
    return render_template_string(base_style+"<div style='text-align:center;margin-top:100px'><h1>"+c+"</h1><a href='/dashboard'>Back</a></div>")
@app.route("/logout")
def logout():session.clear();return redirect("/")
if __name__=="__main__":app.run()
