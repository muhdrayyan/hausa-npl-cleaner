import re
import unicodedata

class HausaCleanerConfig:
    """
    Manages the parameters and linguistic rules for the Hausa Text Cleaner.
    By isolating these rules into a configuration class, we make the engine modular.
    """
    def __init__(self, preserve_hooks: bool = True, strip_diacritics: bool = True, custom_stopwords: list = None):
        self.preserve_hooks = preserve_hooks
        self.strip_diacritics = strip_diacritics

        self.hook_replacement_map = {
            'ɓ': 'b', 'Ɓ': 'B',
            'ɗ': 'd', 'Ɗ': 'D',
            'ƙ': 'k', 'Ƙ': 'K',
            'ƴ': 'y', 'Ƴ': 'Y'
        }

        # Base Hausa stopwords
        base_stopwords = {
            "na", "da", "ta", "ce", "ya", "su", "an", "in", "ko", "ku", 
            "mu", "ka", "ki", "wa", "ma", "wannan", "wadannan", "ga"
        }

        # Merge extra custom stopwords if provided
        if custom_stopwords:
            base_stopwords.update(custom_stopwords)

        self.stopwords = base_stopwords


class HausaTextCleaner:
    """
    The main processing engine that transforms raw, messy Hausa text 
    into clean, normalized tokens using a multi-stage pipeline.
    """
    def __init__(self, config: HausaCleanerConfig):
        self.config = config

    def clean(self, text: str) -> list:
        """
        The entry point that coordinates the entire text-cleaning pipeline.
        It takes a raw string and returns a list of pristine tokens.
        """
        if not text:
            return []
        
        # Stage 1: Standardize casing
        text = text.lower()

        # Stage 2: Normalize Unicode characters
        text = self.normalize_unicode(text)

        # Stage 3: Wipe out noise like URLs, emails, and social media handles
        text = self.remove_noise(text)

        # Stage 4: Handle Hausa-specific orthographic features
        text = self.handle_hausa_features(text)

        # Stage 5: Convert string into individual word tokens
        tokens = self.tokenize(text)

        # Stage 6: Filter out high-frequency Hausa stopwords
        tokens = self.filter_stopwords(tokens)

        return tokens
        
    def normalize_unicode(self, text: str) -> str:
        """
        Decomposes combined Unicode characters so accents/diacritics can be 
        isolated and stripped uniformly based on configuration settings.
        """
        if self.config.strip_diacritics:
            decomposed = unicodedata.normalize('NFD', text)
            # Use .join() instead of .joint()
            stripped_text = "".join(char for char in decomposed if not unicodedata.combining(char))
            return stripped_text
            
        return unicodedata.normalize('NFC', text)
        
    def remove_noise(self, text: str) -> str:
        """
        Uses compiled Regular Expressions to instantly strip out URLs, 
        email addresses, social media handles, and numeric digits.
        """
        # 1. Strip URLs (matches http, https, and www. links)
        self.url_pattern = re.compile(r'https?://\S+|www\.\S+')
        text = self.url_pattern.sub('', text)
        
        # 2. Strip Email Addresses (matches username@domain.com)
        email_pattern = r'\S+@\S+\.\S+'
        text = re.sub(email_pattern, '', text)

        # 3. Strip Social Media Handles (matches @username)
        handle_pattern = r'@\S+'
        text = re.sub(handle_pattern, '', text)

        # 4. Strip Numeric Digits (matches isolated regular numbers)
        digit_pattern = r'\d+'
        text = re.sub(digit_pattern, '', text)

        return text

    def handle_hausa_features(self, text: str) -> str:
        """
        Manages Hausa orthographic specifics: preserves internal word apostrophes 
        (glottal stops/'y digraphs), strips general punctuation, and optionally 
        normalizes hooked letters based on configuration flags.
        """
        if not self.config.preserve_hooks:
            for hooked_char, replacement in self.config.hook_replacement_map.items():
                text = text.replace(hooked_char, replacement)

        # Protect internal word apostrophes (e.g., "ba'a", "'yar")
        text = re.sub(r"(?<=\w)'(?=\w)|(?<=\b)'(?=y\b)", "__APOSTROPHE__", text)

        # Strip general punctuation (except words and spaces)
        text = re.sub(r"[^\w\s]", "", text)

        # Restore internal apostrophes
        text = text.replace("__APOSTROPHE__", "'")
        return text

    def tokenize(self, text: str) -> list:
        """
        Splits the cleaned string into an array of individual word tokens 
        and discards residual empty spaces.
        """
        raw_tokens = text.split()
        tokens = [token for token in raw_tokens if token.strip()]
        return tokens
        
    def filter_stopwords(self, tokens: list) -> list:
        """
        Filters out high-frequency structural Hausa stopwords using our 
        O(1) high-speed Set lookup.
        """
        clean_tokens = [token for token in tokens if token not in self.config.stopwords]
        return clean_tokens


# =====================================================================
# VERIFICATION BLOCK: Running a real test sample
# =====================================================================
if __name__ == "__main__":
    # 1. Initialize configuration (keep hooked letters, strip accents)
    config = HausaCleanerConfig(preserve_hooks=True, strip_diacritics=True)
    
    # 2. Instantiate our engine
    cleaner = HausaTextCleaner(config=config)
    
    # 3. Messy raw Hausa sample string with URLs, numbers, accents, quotes & hooks
    raw_hausa_text = """
    Sannu da zuwa! Málàmí yá kàwó líttàfí ga Ɗana da Ƙanena. 
    Ziyarci https://bbc.com/hausa ko 'ya'yan sun ce "ba'a yi haka" @user123 in 2026!
    """
    
    # 4. Process the text through our cleaner
    cleaned_result = cleaner.clean(raw_hausa_text)
    
    print("--- RAW TEXT ---")
    print(raw_hausa_text)
    print("\n--- CLEANED TOKENS ---")
    print(cleaned_result)