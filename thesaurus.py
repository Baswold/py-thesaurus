class Thesaurus:
    def __init__(self):
        self.words = {}
    
    def add_word(self, word, synonyms=None):
        if synonyms is None:
            synonyms = []
        word = word.lower()
        if word not in self.words:
            self.words[word] = set()
        for synonym in synonyms:
            self.words[word].add(synonym.lower())
            if synonym.lower() not in self.words:
                self.words[synonym.lower()] = set()
            self.words[synonym.lower()].add(word)
    
    def add_synonym(self, word, synonym):
        word = word.lower()
        synonym = synonym.lower()
        if word not in self.words:
            self.words[word] = set()
        if synonym not in self.words:
            self.words[synonym] = set()
        self.words[word].add(synonym)
        self.words[synonym].add(word)
    
    def remove_word(self, word):
        word = word.lower()
        if word in self.words:
            synonyms = self.words[word].copy()
            for synonym in synonyms:
                if synonym in self.words:
                    self.words[synonym].discard(word)
            del self.words[word]
    
    def get_synonyms(self, word):
        word = word.lower()
        return list(self.words.get(word, set()))
    
    def find_synonyms(self, word):
        return self.get_synonyms(word)
    
    def __str__(self):
        return f"Thesaurus with {len(self.words)} words"
    
    def __repr__(self):
        return self.__str__()


if __name__ == "__main__":
    thesaurus = Thesaurus()
    
    thesaurus.add_word("happy", ["joyful", "cheerful", "glad", "pleased"])
    thesaurus.add_word("sad", ["unhappy", "sorrowful", "dejected", "melancholy"])
    thesaurus.add_word("big", ["large", "huge", "enormous", "massive"])
    thesaurus.add_word("small", ["tiny", "little", "miniature", "petite"])
    
    print("Python Thesaurus Demo")
    print("=" * 20)
    print(f"Synonyms for 'happy': {thesaurus.get_synonyms('happy')}")
    print(f"Synonyms for 'sad': {thesaurus.get_synonyms('sad')}")
    print(f"Synonyms for 'big': {thesaurus.get_synonyms('big')}")
    print(f"Synonyms for 'small': {thesaurus.get_synonyms('small')}")
    
    thesaurus.add_synonym("happy", "elated")
    print(f"After adding 'elated': {thesaurus.get_synonyms('happy')}")
    print(f"Synonyms for 'elated': {thesaurus.get_synonyms('elated')}")