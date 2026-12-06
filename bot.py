import os
from threading import Thread
from flask import Flask
import discord
from discord.ext import commands

# ==========================================
# ⚙️ CONFIGURAÇÕES (COLOQUE OS IDs SEM ASPAS)
# ==========================================
TOKEN = os.getenv("TOKEN")
ID_CANAL_RESPOSTAS = 123456789012345678  # ID do canal #respostas
ID_CARGO_STAFF = 123456789012345678      # ID do cargo que vai avaliar (ex: @FarPlay | dono00 ou moderador)

# ==========================================
# 🌐 SERVIDOR WEB PARA O RENDER / UPTIMEROBOT
# ==========================================
app = Flask('')

@app.route('/')
def home():
    return "Bot de Formulário Online!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def manter_online():
    t = Thread(target=run_web)
    t.start()

# ==========================================
# 📋 JANELA DO FORMULÁRIO (5 PERGUNTAS)
# ==========================================
class ModalFormulario(discord.ui.Modal, title="📋 Formulário de Recrutamento - FarPlay"):
    # O Discord permite no máximo 5 perguntas por janela (Modal)
    p1 = discord.ui.TextInput(
        label="1. Qual seu nome e idade?",
        placeholder="Ex: João, 18 anos",
        style=discord.TextStyle.short,
        required=True
    )
    p2 = discord.ui.TextInput(
        label="2. Qual vaga você deseja?",
        placeholder="Ex: Suporte, Moderador, Otimizador...",
        style=discord.TextStyle.short,
        required=True
    )
    p3 = discord.ui.TextInput(
        label="3. Quanto tempo livre você tem por dia?",
        placeholder="Ex: 4 horas na parte da tarde e noite",
        style=discord.TextStyle.short,
        required=True
    )
    p4 = discord.ui.TextInput(
        label="4. Já teve experiência na área?",
        placeholder="Conte resumidamente onde já trabalhou ou o que sabe fazer...",
        style=discord.TextStyle.paragraph,
        required=True
    )
    p5 = discord.ui.TextInput(
        label="5. Por que devemos escolher você?",
        placeholder="Fale um pouco sobre seu diferencial...",
        style=discord.TextStyle.paragraph,
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        canal_respostas = interaction.guild.get_channel(ID_CANAL_RESPOSTAS)
        cargo_staff = interaction.guild.get_role(ID_CARGO_STAFF)

        if not canal_respostas:
            return await interaction.response.send_message("❌ Erro: Canal de respostas não configurado.", ephemeral=True)

        # Monta o Embed bonito com as 5 respostas
        embed = discord.Embed(
            title="📩 Novo Formulário Recebido!",
            description=f"**Candidato:** {interaction.user.mention} (`{interaction.user.name}` | ID: `{interaction.user.id}`)",
            color=discord.Color.gold()
        )
        embed.set_thumbnail(url=interaction.user.display_avatar.url)
        embed.add_field(name="1. Nome e Idade", value=self.p1.value, inline=False)
        embed.add_field(name="2. Vaga Desejada", value=self.p2.value, inline=False)
        embed.add_field(name="3. Disponibilidade", value=self.p3.value, inline=False)
        embed.add_field(name="4. Experiência", value=self.p4.value, inline=False)
        embed.add_field(name="5. Por que escolher você?", value=self.p5.value, inline=False)

        mencao = cargo_staff.mention if cargo_staff else ""
        await canal_respostas.send(content=mencao, embed=embed)

        await interaction.response.send_message("✅ Seu formulário foi enviado com sucesso para nossa equipe!", ephemeral=True)

# ==========================================
# 🔘 BOTÃO QUE ABRE O FORMULÁRIO
# ==========================================
class PainelFormulario(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Preencher Formulário", style=discord.ButtonStyle.primary, emoji="📝", custom_id="abrir_form_5_perguntas")
    async def abrir_form(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ModalFormulario())

# ==========================================
# 🤖 INICIALIZAÇÃO DO BOT
# ==========================================
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    bot.add_view(PainelFormulario())
    print(f"Bot de Formulário online como {bot.user}")

@bot.command()
@commands.has_permissions(administrator=True)
async def formulario(ctx):
    embed = discord.Embed(
        title="📝 Recrutamento - FarPlay Optimization",
        description="Quer fazer parte da nossa equipe? Clique no botão abaixo e responda às 5 perguntas.",
        color=discord.Color.gold()
    )
    await ctx.send(embed=embed, view=PainelFormulario())

manter_online()
bot.run(TOKEN)
