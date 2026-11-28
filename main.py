import discord
from discord.ext import tasks
import requests
import os
from datetime import datetime, date
import pytz

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))

intents = discord.Intents.default()
client = discord.Client(intents=intents)

jadwal_hari_ini = {}
tanggal_jadwal = None

def ambil_jadwal():
    global jadwal_hari_ini, tanggal_jadwal
    url = "https://api.aladhan.com/v1/timingsByCity"
    params = {"city": "Jakarta", "country": "Indonesia", "method": 20}
    try:
        r = requests.get(url, params=params, timeout=10).json()
        timings = r["data"]["timings"]
        jadwal_hari_ini = {
            "Subuh": timings["Fajr"][:5],
            "Dzuhur": timings["Dhuhr"][:5],
            "Ashar": timings["Asr"][:5],
            "Maghrib": timings["Maghrib"][:5],
            "Isya": timings["Isha"][:5],
        }
        tanggal_jadwal = date.today()
        print(f"Jadwal diambil: {jadwal_hari_ini}")
    except Exception as e:
        print(f"Gagal ambil jadwal: {e}")

def tambah_jam(jam_str, jam_tambah):
    h, m = map(int, jam_str.split(":"))
    total = h*60 + m + jam_tambah*60
    return f"{(total//60)%24:02d}:{total%60:02d}"

async def kirim_pesan(nama_sholat, jam_wib):
    channel = client.get_channel(CHANNEL_ID)
    if not channel:
        return
    jam_wita = tambah_jam(jam_wib, 1)
    jam_wit = tambah_jam(jam_wib, 2)
    tz = pytz.timezone("Asia/Jakarta")
    sekarang = datetime.now(tz)
    hari_list = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
    bulan_list = ["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]
    hari = hari_list[sekarang.weekday()]
    tanggal_str = f"{hari}, {sekarang.day} {bulan_list[sekarang.month-1]} {sekarang.year}"
    pesan = f"""👋🏻 HAII PARA MUSLIM 👋🏻
Sholat {nama_sholat} telah tiba!
udah waktu nya sholat nihh!🕌
Sholat : {nama_sholat}
Jam :
{jam_wib} WIB
{jam_wita} WITA
{jam_wit} WIT
Hari/tanggal : {tanggal_str}
🚫 Guyss seseru apapun game nya tetap laksanakan sholat wajib 5 waktu yaa jangan lupakan kewajiban kita kepada Allah SWT!🕌
yokk sekarang bangun ambil wudhu dan sholat‼️
Abis sholat, baru lanjut mabar lagi yaa! 🎮
yang udah sholat reaction di bawah ya Guyss!"""
    msg = await channel.send(pesan)
    await msg.add_reaction("🕌")
    await msg.add_reaction("✅")

@tasks.loop(minutes=1)
async def cek_jadwal():
    tz = pytz.timezone("Asia/Jakarta")
    sekarang = datetime.now(tz)
    if tanggal_jadwal != date.today():
        ambil_jadwal()
    jam_sekarang = sekarang.strftime("%H:%M")
    for nama, jam in jadwal_hari_ini.items():
        if jam == jam_sekarang and sekarang.second < 10:
            await kirim_pesan(nama, jam)

@client.event
async def on_ready():
    print(f"Bot jalan: {client.user}")
    ambil_jadwal()
    cek_jadwal.start()

client.run(TOKEN)
