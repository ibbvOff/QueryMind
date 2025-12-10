css = """
<style>
.chat-message {
    padding: 1.2rem;
    border-radius: 0.8rem;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: flex-start;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    transition: transform 0.2s;
}

.chat-message:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0,0,0,0.15);
}

.chat-message.user {
    background: linear-gradient(135deg, #1e2533 0%, #2a3441 100%);
    border-left: 4px solid #4b9fff;
    margin-left: 10%;
}

.chat-message.bot {
    background: linear-gradient(135deg, #2b313e 0%, #1a1f2e 100%);
    border-left: 4px solid #56f57c;
    margin-right: 10%;
}

.chat-message .avatar {
    width: 50px;
    height: 50px;
    min-width: 50px;
    margin-right: 1rem;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.1);
    border-radius: 50%;
    padding: 5px;
}

.chat-message .avatar img {
    max-width: 100%;
    max-height: 100%;
    border-radius: 50%;
    object-fit: cover;
}

.chat-message .message {
    flex: 1;
    color: #ffffff;
    line-height: 1.6;
    word-wrap: break-word;
    overflow-wrap: break-word;
}

.chat-message .message p {
    margin: 0.5rem 0;
}

.chat-message .message p:first-child {
    margin-top: 0;
}

.chat-message .message p:last-child {
    margin-bottom: 0;
}

.chat-message .message code {
    background-color: rgba(0, 0, 0, 0.3);
    padding: 0.2rem 0.4rem;
    border-radius: 0.3rem;
    font-family: 'Courier New', monospace;
    font-size: 0.9em;
}

.chat-message .message pre {
    background-color: rgba(0, 0, 0, 0.3);
    padding: 1rem;
    border-radius: 0.5rem;
    overflow-x: auto;
    margin: 0.5rem 0;
}

.chat-message .message ul,
.chat-message .message ol {
    margin: 0.5rem 0;
    padding-left: 1.5rem;
}

.chat-message .message li {
    margin: 0.3rem 0;
}

.chat-message .message strong {
    color: #4b9fff;
    font-weight: 600;
}

.chat-message.bot .message strong {
    color: #56f57c;
}

/* Анімація появи повідомлень */
@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.chat-message {
    animation: fadeIn 0.3s ease-out;
}

/* Адаптивність для мобільних */
@media (max-width: 768px) {
    .chat-message.user {
        margin-left: 0;
    }
    
    .chat-message.bot {
        margin-right: 0;
    }
    
    .chat-message .avatar {
        width: 40px;
        height: 40px;
        min-width: 40px;
    }
}

/* Плавна прокрутка */
html {
    scroll-behavior: smooth;
}

/* Стилі для індикатора завантаження */
.loading-indicator {
    display: inline-block;
    width: 20px;
    height: 20px;
    border: 3px solid rgba(255,255,255,.3);
    border-radius: 50%;
    border-top-color: #56f57c;
    animation: spin 1s ease-in-out infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}
</style>
"""

def escape_html(text):
    """Escapes HTML symbols for security."""
    import html
    return html.escape(text)

def format_message(text):
    """Formats the message with support for basic markdown."""
    import re
    
    text = escape_html(text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'(?<!\*)\*([^*]+?)\*(?!\*)', r'<em>\1</em>', text)
    text = re.sub(r'`([^`]+?)`', r'<code>\1</code>', text)
    text = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', r'<a href="\2" target="_blank">\1</a>', text)
    text = text.replace('\n', '<br>')
    
    return text

user_template = """
<div class="chat-message user">
    <div class="avatar">
        <img src="https://i.ibb.co/rdZC7LZ/Photo-logo-1.png" alt="User" />
    </div>
    <div class="message">{{MSG}}</div>
</div>
"""

bot_template = """
<div class="chat-message bot">
    <div class="avatar">
        <img src="https://i.ibb.co/cN0nmSj/Screenshot-2023-05-28-at-02-37-21.png" alt="Bot" />
    </div>
    <div class="message">{{MSG}}</div>
</div>
"""
