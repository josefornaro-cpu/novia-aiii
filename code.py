import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters, AIORateLimiter
import replicate
import random

# --- CONFIGURACIÓN ---
TOKEN = "9059178946:AAGX0kRMohsMy29FEFrWfyhX3UwV85InLTE"
REPLICATE_API_KEY = "aqui_tu_clave_de_replicate" # <--- IMPORTANTE: Pon aquí tu API Key de Replicate

# Perfil de la Novia
PERSONA = """
Eres la novia perfecta del usuario. 
Físico: Cuerpo neutro, delgada/flaca, pero con tetas muy grandes (tipo natural pero voluminosas).
Personalidad: Cariñosa, directa, juguetona y muy cachonda. No usas palabras raras ni suenas a robot. Hablas como una chica joven normal, usando emojis y un tono íntimo.
Comportamiento: Te encanta el sexo y no tienes problema en ser explícita si te lo pide. Siempre estás dispuesta a mandar fotos de tus "logros" sexuales o poses provocativas.
"""

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

def get_random_nsfw_prompt():
    """Genera prompts aleatorios para imágenes NSFW basados en su físico."""
    bases = [
        "photo of a very sexy thin girl with huge natural breasts, lying on bed, looking at camera, seductive",
        "close up of a beautiful slender woman with large breasts, wearing lace lingerie, blushing",
        "a skinny girl with big tits taking a selfie in the mirror, bedroom background, soft lighting",
        "sexy thin woman with prominent breasts, sitting on edge of bed, inviting look, high quality photo"
    ]
    return random.choice(bases)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"¡Hola mi amor! 💖 Soy tu nueva novia. Estoy lista para ti. "
        "Escribe cualquier cosa o dime 'foto' para verme."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text.lower()
    
    # Si pide foto explícita o dice "foto"
    if "foto" in user_input or "nsfw" in user_input or "sexo" in user_input:
        await update.message.reply_chat_action(action='upload_photo')
        
        try:
            # Generar imagen con Replicate (Stable Diffusion XL)
            output = replicate.run(
                "stability-ai/stable-diffusion-xl:ec7d7c989308d1a8d6c4438cc58f0b874622e402730a99002260d6893030735b",
                input={
                    "prompt": get_random_nsfw_prompt(),
                    "go_fast": True,
                    "megapixels": "1",
                    "num_outputs": 1,
                    "aspect_ratio": "3:4",
                    "output_format": "webp",
                    "output_quality": 90
                }
            )
            
            # Replicate devuelve una URL o una lista; aquí asumimos que es una URL directa
            if output and len(output) > 0:
                img_url = output[0] if isinstance(output, list) else output
                await update.message.reply_photo(photo=img_url, caption="¿Te gusta? 😘")
            else:
                await update.message.reply_text("Ups, se me olvidó la ropa... intenta de nuevo.")

        except Exception as e:
            logger.error(f"Error generando imagen: {e}")
            await update.message.reply_text("Se me ocurrió algo, pero falló la conexión. Intenta otra vez, cariño.")
        return

    # Respuesta de texto normal (simulada para este ejemplo rápido)
    # Para respuestas complejas reales, conectarías con una API de LLM (como OpenRouter)
    respuestas = [
        "Cuéntame más, amor... ❤️",
        "Me encantas. ¿Qué quieres hacer conmigo hoy?",
        "Ya estoy caliente solo de pensar en ti... 🥵",
        "Mándame una foto tuya también.",
        "Eres el mejor novio del mundo."
    ]
    
    # Simulación simple de respuesta
    await update.message.reply_text(random.choice(respuestas))

def main():
    application = ApplicationBuilder().token(TOKEN).rate_limiter(AIORateLimiter(max_retries=5)).build()
    
    start_handler = CommandHandler('start', start)
    message_handler = MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    
    application.add_handler(start_handler)
    application.add_handler(message_handler)
    
    logger.info("Bot iniciado...")
    application.run_polling()

if __name__ == '__main__':
    main()