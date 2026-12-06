import subprocess, sys
subprocess.check_call([sys.executable, "-m", "pip", "install", "discord.py", "flask"])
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
ID_CARGO_STAFF = 123456789012345678      # ID do cargo que será marcado para avaliar (ex: @FarPlay | dono00)
ID_CARGO_APROVADO = 123456789012345678   # ID do cargo que o candidato ganha ao ser aprovado (ex: @Suporte)

# ==========================================
# ✏️ PERSONALIZE AS 5 PERGUNTAS AQUI
# (Atenção: O Discord limita o título da pergunta a 45 caracteres!)
# ==========================================
PERGUNTA_1 = "1. Qual seu nome e idade?"
EXEMPLO_1  = "Ex: João, 18 anos"

PERGUNTA_2 = "2. Qual vaga você deseja?"
EXEMPLO_2  = "Ex: Suporte, Moderador..."

PERGUNTA_3 = "3. Quanto tempo livre você tem por dia?"
EXEMPLO_3  = "Ex: 4 horas na parte da tarde e noite"

PERGUNTA_4 = "4. Já teve experiência na área?"
EXEMPLO_4  = "Conte resumidamente o que você sabe fazer..."

PERGUNTA_5 = "5. Por que devemos escolher você?"
EXEMPLO_5  = "Fale um pouco sobre seu diferencial..."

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
# ✅❌ BOTÕES DE APROVAR E RECUSAR (NO #RESPOSTAS)
# ==========================================
class ViewAvaliacao(discord.ui.View):
    def __init__(self, id_candidato: int):
        super().__init__(timeout=None)
        self.id_candidato = id_candidato

    @discord.ui.button(label="Aprovar", style=discord.ButtonStyle.success, emoji="✅")
    async def aprovar(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        membro = guild.get_member(self.id_candidato)
        cargo_aprovado = guild.get_role(ID_CARGO_APROVADO)

        # Tenta dar o cargo automaticamente
        aviso_cargo = ""
        if membro and cargo_aprovado:
            try:
                await membro.add_roles(cargo_aprovado)
                aviso_cargo = f"\n🎖️ Cargo {cargo_aprovado.mention} entregue automaticamente!"
            except Exception:
                aviso_cargo = "\n⚠️ *Não consegui entregar o cargo (verifique se o cargo do bot está acima).* "

        # Tenta avisar o candidato no privado (DM)
        if membro:
            try:
                await membro.send(f"🎉 Parabéns! Seu formulário na **{guild.name}** foi **APROVADO** por {interaction.user.name}!")
            except Exception:
                pass

        # Atualiza o Embed no #respostas e trava os botões
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.green()
        embed.add_field(name="📋 Resultado", value=f"✅ **APROVADO** por {interaction.user.mention}{aviso_cargo}", inline=False)

        for item in self.children:
            item.disabled = True

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Recusar", style=discord.ButtonStyle.danger, emoji="❌")
    async def recusar(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        membro = guild.get_member(self.id_candidato)

        # Tenta avisar o candidato no privado (DM)
        if membro:
            try:
                await membro.send(f"Olá! Infelizmente seu formulário na **{guild.name}** foi **RECUSADO** desta vez. Tente novamente no futuro!")
            except Exception:
                pass

        # Atualiza o Embed no #respostas e trava os botões
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.red()
        embed.add_field(name="📋 Resultado", value=f"❌ **RECUSADO** por {interaction.user.mention}", inline=False)

        for item in self.children:
            item.disabled = True

        await interaction.response.edit_message(embed=embed, view=self)

# ==========================================
# 📋 JANELA DO FORMULÁRIO (5 PERGUNTAS)
# ==========================================
class ModalFormulario(discord.ui.Modal, title="📋 Formulário - FarPlay Optimization"):
    p1 = discord.ui.TextInput(label=PERGUNTA_1, placeholder=EXEMPLO_1, style=discord.TextStyle.short, required=True)
    p2 = discord.ui.TextInput(label=PERGUNTA_2, placeholder=EXEMPLO_2, style=discord.TextStyle.short, required=True)
    p3 = discord.ui.TextInput(label=PERGUNTA_3, placeholder=EXEMPLO_3, style=discord.TextStyle.short, required=True)
    p4 = discord.ui.TextInput(label=PERGUNTA_4, placeholder=EXEMPLO_4, style=discord.TextStyle.paragraph, required=True)
    p5 = discord.ui.TextInput(label=PERGUNTA_5, placeholder=EXEMPLO_5, style=discord.TextStyle.paragraph, required=True)

    async def on_submit(self, interaction: discord.Interaction):
        canal_respostas = interaction.guild.get_channel(ID_CANAL_RESPOSTAS)
        cargo_staff = interaction.guild.get_role(ID_CARGO_STAFF)

        if not canal_respostas:
            return await interaction.response.send_message("❌ Erro: Canal de respostas não configurado.", ephemeral=True)

        embed = discord.Embed(
            title="📩 Novo Formulário Recebido!",
            description=f"**Candidato:** {interaction.user.mention} (`{interaction.user.name}` | ID: `{interaction.user.id}`)",
            color=discord.Color.gold()
        )
        embed.set_thumbnail(url=interaction.user.display_avatar.url)
        embed.add_field(name=PERGUNTA_1, value=self.p1.value, inline=False)
        embed.add_field(name=PERGUNTA_2, value=self.p2.value, inline=False)
        embed.add_field(name=PERGUNTA_3, value=self.p3.value, inline=False)
        embed.add_field(name=PERGUNTA_4, value=self.p4.value, inline=False)
        embed.add_field(name=PERGUNTA_5, value=self.p5.value, inline=False)

        mencao = cargo_staff.mention if cargo_staff else ""
        await canal_respostas.send(content=mencao, embed=embed, view=ViewAvaliacao(interaction.user.id))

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
intents.members = True  # Necessário para entregar o cargo ao aprovar!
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
