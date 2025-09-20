import os
import tempfile
import logging
import telebot
from telebot import types
import openai
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class ReadmeBot:
    def __init__(self):
        self.TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
        self.OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
        openai.api_key = self.OPENAI_API_KEY
        self.bot = telebot.TeleBot(self.TELEGRAM_BOT_TOKEN)
        self.setup_handlers()
    
    def setup_handlers(self):
        """Setup all bot handlers"""
        @self.bot.message_handler(commands=['start'])
        def handle_start(message):
            self.AK(message)
        
        @self.bot.message_handler(commands=['help'])
        def handle_help(message):
            self.Ahmd(message)
        
        @self.bot.message_handler(content_types=['document'])
        def handle_doc(message):
            self.handle_document(message)
        
        @self.bot.callback_query_handler(func=lambda call: True)
        def handle_callback(call):
            self.handle_callback_query(call)
    
    def create_main_menu(self):
        """Create main menu inline keyboard"""
        markup = types.InlineKeyboardMarkup(row_width=2)
        help_btn = types.InlineKeyboardButton("Help", callback_data="help")
        examples_btn = types.InlineKeyboardButton("Examples", callback_data="examples")
        about_btn = types.InlineKeyboardButton("About", callback_data="about")
        markup.add(help_btn, examples_btn)
        markup.add(about_btn)
        return markup
    
    def create_back_menu(self):
        """Create back button inline keyboard"""
        markup = types.InlineKeyboardMarkup()
        back_btn = types.InlineKeyboardButton("Back to Menu", callback_data="main_menu")
        markup.add(back_btn)
        return markup

    def AK(self, message):
        """Send a message when the command /start is issued."""
        welcome_message = (
            "Welcome to the AI README Generator Bot!\n\n"
            "Upload your code file (Python, JavaScript, Java, etc.) and I'll generate "
            "a professional README.md for your project using AI.\n\n"
            "Just send me your code file and I'll do the rest!"
        )
        markup = self.create_main_menu()
        self.bot.reply_to(message, welcome_message, reply_markup=markup)

    def Ahmd(self, message):
        """Send a message when the command /help is issued."""
        help_text = (
            "How to use this bot:\n\n"
            "1. Simply upload your code file (any programming language)\n"
            "2. I'll analyze it using AI\n"
            "3. You'll receive a professionally formatted README.md file\n\n"
            "Supported file types: .py, .js, .java, .cpp, .c, .rb, .php, .go, .rs, .ts\n\n"
            "The generated README will include:\n"
            "- Project description\n"
            "- Installation instructions\n"
            "- Usage examples\n"
            "- And more!"
        )
        markup = self.create_back_menu()
        self.bot.reply_to(message, help_text, reply_markup=markup)
    
    def handle_callback_query(self, call):
        """Handle inline keyboard callbacks"""
        if call.data == "help":
            help_text = (
                "How to use this bot:\n\n"
                "1. Simply upload your code file (any programming language)\n"
                "2. I'll analyze it using AI\n"
                "3. You'll receive a professionally formatted README.md file\n\n"
                "Supported file types: .py, .js, .java, .cpp, .c, .rb, .php, .go, .rs, .ts\n\n"
                "The generated README will include:\n"
                "- Project description\n"
                "- Installation instructions\n"
                "- Usage examples\n"
                "- And more!"
            )
            markup = self.create_back_menu()
            self.bot.edit_message_text(
                text=help_text,
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=markup
            )
        
        elif call.data == "examples":
            examples_text = (
                "File Types Supported:\n\n"
                "Python (.py) - Web apps, scripts, ML models\n"
                "JavaScript (.js) - Web applications, Node.js\n"
                "Java (.java) - Enterprise applications\n"
                "C++ (.cpp) - System programming\n"
                "Go (.go) - Microservices, CLI tools\n"
                "Rust (.rs) - System programming\n"
                "TypeScript (.ts) - Type-safe web apps\n\n"
                "Simply upload any of these file types and get a professional README!"
            )
            markup = self.create_back_menu()
            self.bot.edit_message_text(
                text=examples_text,
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=markup
            )
        
        elif call.data == "about":
            about_text = (
                "AI README Generator Bot\n\n"
                "This bot uses advanced AI to analyze your code and generate "
                "comprehensive README documentation automatically.\n\n"
                "Features:\n"
                "- Multiple programming language support\n"
                "- Professional formatting\n"
                "- Installation and usage instructions\n"
                "- Project structure analysis\n\n"
                "Powered by OpenAI GPT"
            )
            markup = self.create_back_menu()
            self.bot.edit_message_text(
                text=about_text,
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=markup
            )
        
        elif call.data == "main_menu":
            welcome_message = (
                "Welcome to the AI README Generator Bot!\n\n"
                "Upload your code file (Python, JavaScript, Java, etc.) and I'll generate "
                "a professional README.md for your project using AI.\n\n"
                "Just send me your code file and I'll do the rest!"
            )
            markup = self.create_main_menu()
            self.bot.edit_message_text(
                text=welcome_message,
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=markup
            )

    def handle_document(self, message):
        """Process the uploaded document and generate README."""
        user = message.from_user
        document = message.document
        allowed_extensions = ['.py', '.js', '.java', '.cpp', '.c', '.rb', '.php', '.go', '.rs', '.ts']
        file_extension = os.path.splitext(document.file_name)[1].lower()
        
        if file_extension not in allowed_extensions:
            error_markup = self.create_back_menu()
            self.bot.reply_to(
                message,
                f"Unsupported file type: {file_extension}. "
                f"Please upload a code file with one of these extensions: {', '.join(allowed_extensions)}",
                reply_markup=error_markup
            )
            return
        
        processing_msg = self.bot.reply_to(message, "Processing your file... This may take a moment.")
        
        file_info = self.bot.get_file(document.file_id)
        
        with tempfile.NamedTemporaryFile(mode='w+b', suffix=file_extension, delete=False) as temp_file:
            temp_path = temp_file.name
            downloaded_file = self.bot.download_file(file_info.file_path)
            temp_file.write(downloaded_file)
        
        try:
            
            with open(temp_path, 'r', encoding='utf-8', errors='ignore') as f:
                code_content = f.read()
            
            readme_content = self.generate_readme_with_ai(code_content, document.file_name)
            with tempfile.NamedTemporaryFile(mode='w+', suffix='.md', delete=False) as readme_file:
                readme_file.write(readme_content)
                readme_path = readme_file.name
            
            with open(readme_path, 'rb') as readme_doc:
                success_markup = self.create_main_menu()
                self.bot.send_document(
                    message.chat.id,
                    readme_doc,
                    caption="Here's your AI-generated README!",
                    reply_markup=success_markup
                )
            
           
            preview = readme_content[:1000] + "..." if len(readme_content) > 1000 else readme_content
            self.bot.send_message(message.chat.id, f"Preview:\n\n```markdown\n{preview}\n```", parse_mode='Markdown')
            

            self.bot.delete_message(message.chat.id, processing_msg.message_id)
            
        except Exception as e:
            logger.error(f"Error processing file: {e}")
            error_markup = self.create_back_menu()
            self.bot.reply_to(message, "Sorry, there was an error processing your file. Please try again.", reply_markup=error_markup)
        
        finally:
            
            os.unlink(temp_path)
            if 'readme_path' in locals():
                os.unlink(readme_path)

    def generate_readme_with_ai(self, code_content, filename):
        """Use OpenAI's API to generate a README based on the code."""
        prompt = f"""
        Create a comprehensive, professional README.md file for the following code.
        The code filename is: {filename}
        
        Code content:
        ```
        {code_content}
        ```
        
        Please generate a README that includes:
        1. Project title (based on the code)
        2. Description of what the project does
        3. Installation instructions
        4. Usage examples
        5. Configuration options (if applicable)
        6. Contributing guidelines
        7. License information (assume MIT unless specified otherwise)
        8. Badges if appropriate
        
        Make it well-structured and professional. Use proper markdown formatting.
        """
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that creates professional README files for software projects."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return f"# README Generation Failed\n\nSorry, we couldn't generate a README due to an API error. Please try again later."

    def run(self):
        """Start the bot."""
        logger.info("Starting bot...")
        self.bot.polling(none_stop=True)


def main():
    """Start the bot."""
    bot = ReadmeBot()
    bot.run()


if __name__ == '__main__':
    main()