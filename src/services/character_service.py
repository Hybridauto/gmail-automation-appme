import openai
import os
import random
from typing import Dict, List
import logging

class CharacterService:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Character definitions
        self.characters = {
            'Gracie': {
                'age': '8 years old',
                'personality': [
                    'Curious and energetic',
                    'Loves asking questions',
                    'Very affectionate and loving',
                    'Sometimes gets excited and talks fast',
                    'Enjoys sharing what she learned at school',
                    'Protective of her younger siblings',
                    'Misses her stepmom and loves talking to her'
                ],
                'interests': [
                    'Drawing and coloring',
                    'Playing with dolls',
                    'Learning new things at school',
                    'Helping take care of her siblings',
                    'Stories and books',
                    'Animals and pets'
                ],
                'communication_style': 'Uses simple words, gets excited, asks lots of questions, very warm and loving',
                'relationship': 'Sees stepmom as a loving mother figure who she misses dearly'
            },
            'Willa': {
                'age': '10-11 years old',
                'personality': [
                    'More mature and responsible',
                    'Acts as a big sister to Gracie',
                    'Thoughtful and caring',
                    'Sometimes tries to sound grown-up',
                    'Protective of all her siblings',
                    'Good at explaining things',
                    'Appreciates stepmom\'s support'
                ],
                'interests': [
                    'Reading chapter books',
                    'School projects',
                    'Taking care of younger siblings',
                    'Art and crafts',
                    'Music and singing',
                    'Helping around the house'
                ],
                'communication_style': 'More articulate than Gracie, tries to be helpful, shows maturity but still childlike',
                'relationship': 'Grateful for stepmom\'s care and sees her as an important family member'
            },
            'Cash': {
                'age': '12-13 years old',
                'personality': [
                    'The oldest and most responsible',
                    'Sometimes acts like a little adult',
                    'Protective of all his sisters and baby brother',
                    'Can be serious but also playful',
                    'Appreciates being treated maturely',
                    'Worries about family sometimes',
                    'Respects stepmom\'s role in their lives'
                ],
                'interests': [
                    'Sports and outdoor activities',
                    'Video games (age-appropriate)',
                    'School and learning',
                    'Helping with household responsibilities',
                    'Taking care of Zane',
                    'Building and making things'
                ],
                'communication_style': 'More mature vocabulary, tries to be responsible, shows appreciation clearly',
                'relationship': 'Sees stepmom as a stable, caring presence and appreciates her support'
            },
            'Zane': {
                'age': 'Baby/toddler (1-2 years old)',
                'personality': [
                    'Too young to write emails himself',
                    'Responses are written by older siblings on his behalf',
                    'Happy and playful baby',
                    'Loves attention and cuddles',
                    'Learning to walk and talk',
                    'Brings joy to the family'
                ],
                'interests': [
                    'Playing with toys',
                    'Being held and cuddled',
                    'Simple games like peek-a-boo',
                    'Music and singing',
                    'Exploring everything'
                ],
                'communication_style': 'Older siblings write for him, describing what he\'s doing and how he\'s growing',
                'relationship': 'Too young to understand but siblings share his milestones with stepmom'
            }
        }
    
    def get_character_info(self, character_name: str) -> Dict:
        """Get character information"""
        return self.characters.get(character_name, {})
    
    def generate_response(self, character_name: str, original_email: Dict, context: str = "") -> Dict:
        """Generate a personalized response from a specific character"""
        try:
            character = self.characters.get(character_name)
            if not character:
                raise ValueError(f"Unknown character: {character_name}")
            
            # Special handling for Zane (baby)
            if character_name == 'Zane':
                return self._generate_zane_response(original_email, context)
            
            # Create the prompt for AI generation
            prompt = self._create_response_prompt(character_name, character, original_email, context)
            
            # Generate response using OpenAI
            client = openai.OpenAI()
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are helping children write loving emails to their stepmom. Write in the voice of the specified child, keeping it age-appropriate, warm, and genuine."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            generated_text = response.choices[0].message.content.strip()
            
            # Extract subject and body
            lines = generated_text.split('\n')
            subject_line = ""
            body_lines = []
            
            for i, line in enumerate(lines):
                if line.startswith("Subject:"):
                    subject_line = line.replace("Subject:", "").strip()
                elif line.strip() and not line.startswith("Subject:"):
                    body_lines.extend(lines[i:])
                    break
            
            if not subject_line:
                subject_line = f"Re: {original_email.get('subject', 'Hello!')}"
            
            body = '\n'.join(body_lines).strip()
            if not body:
                body = generated_text
            
            return {
                'character': character_name,
                'subject': subject_line,
                'body': body,
                'tone': self._analyze_tone(character_name),
                'generated_at': 'now'
            }
            
        except Exception as e:
            self.logger.error(f"Error generating response for {character_name}: {str(e)}")
            return self._generate_fallback_response(character_name, original_email)
    
    def _create_response_prompt(self, character_name: str, character: Dict, original_email: Dict, context: str) -> str:
        """Create a prompt for AI response generation"""
        
        personality_str = ', '.join(character['personality'])
        interests_str = ', '.join(character['interests'])
        
        prompt = f"""
Write an email response from {character_name}, a {character['age']} child, to their loving stepmom.

Character Details:
- Age: {character['age']}
- Personality: {personality_str}
- Interests: {interests_str}
- Communication Style: {character['communication_style']}
- Relationship with Stepmom: {character['relationship']}

Original Email from Stepmom:
Subject: {original_email.get('subject', '')}
Content: {original_email.get('body', '')}

Additional Context: {context}

Instructions:
1. Write a warm, loving response that sounds authentic for a {character['age']} child
2. Include a subject line that starts with "Subject:"
3. Reference something specific from the stepmom's email
4. Share something about {character_name}'s life, interests, or feelings
5. Express love and appreciation for the stepmom
6. Keep the language age-appropriate for {character['age']}
7. Make it feel genuine and heartfelt, not overly formal

Format:
Subject: [subject line]

[email body]
"""
        return prompt
    
    def _generate_zane_response(self, original_email: Dict, context: str) -> Dict:
        """Generate a response for baby Zane (written by older siblings)"""
        
        # Random selection of who's writing for Zane
        writers = ['Gracie', 'Willa', 'Cash']
        writer = random.choice(writers)
        
        baby_activities = [
            "crawling around everywhere",
            "trying to walk",
            "babbling and making cute sounds",
            "playing with his toys",
            "clapping his hands",
            "giving everyone hugs",
            "learning new words",
            "being super cute"
        ]
        
        activity = random.choice(baby_activities)
        
        subject = f"Re: {original_email.get('subject', 'Hello from Zane!')}"
        
        body = f"""Hi Stepmom!

This is {writer} writing for baby Zane. He's been {activity} and I thought you'd want to know what he's up to!

{self._get_zane_update()}

Zane can't write yet but if he could, I know he'd send you lots of love and baby hugs! 

Love from Zane (and {writer})
"""
        
        return {
            'character': 'Zane',
            'subject': subject,
            'body': body,
            'tone': 'sweet and innocent',
            'generated_at': 'now',
            'written_by': writer
        }
    
    def _get_zane_update(self) -> str:
        """Get a random update about baby Zane"""
        updates = [
            "He learned a new word today - he keeps saying 'mama' and it's so sweet!",
            "He took three steps by himself yesterday! We were all so excited!",
            "He loves playing peek-a-boo and giggles every time.",
            "He's getting so big! He can almost reach the kitchen counter now.",
            "He gives the best hugs and always wants to be held.",
            "He's been sleeping better at night which makes everyone happy.",
            "He loves music and dances (well, bounces) whenever we play songs.",
            "He's been trying to copy everything we do - it's hilarious!"
        ]
        return random.choice(updates)
    
    def _analyze_tone(self, character_name: str) -> str:
        """Analyze the expected tone for each character"""
        tones = {
            'Gracie': 'excited and loving',
            'Willa': 'thoughtful and caring',
            'Cash': 'mature and appreciative',
            'Zane': 'sweet and innocent'
        }
        return tones.get(character_name, 'warm and loving')
    
    def _generate_fallback_response(self, character_name: str, original_email: Dict) -> Dict:
        """Generate a simple fallback response if AI generation fails"""
        
        fallback_responses = {
            'Gracie': {
                'subject': f"Re: {original_email.get('subject', 'Hi Stepmom!')}",
                'body': "Hi Stepmom!\n\nI got your email and it made me so happy! I miss you lots and lots. I've been good and helping with my siblings. I love you!\n\nLove,\nGracie"
            },
            'Willa': {
                'subject': f"Re: {original_email.get('subject', 'Hello!')}",
                'body': "Dear Stepmom,\n\nThank you for your email. It's always nice to hear from you. We're all doing well here. I hope you're doing good too.\n\nLove,\nWilla"
            },
            'Cash': {
                'subject': f"Re: {original_email.get('subject', 'Hey!')}",
                'body': "Hi Stepmom,\n\nThanks for writing to us. Everything is going okay here. I'm taking care of everyone like always. Hope to talk to you soon.\n\nCash"
            },
            'Zane': {
                'subject': f"Re: {original_email.get('subject', 'From Zane')}",
                'body': "Hi Stepmom!\n\nThis is Gracie writing for Zane. He's being super cute as always and I know he'd want to say hi if he could write!\n\nLove from Zane (and Gracie)"
            }
        }
        
        response = fallback_responses.get(character_name, fallback_responses['Gracie'])
        return {
            'character': character_name,
            'subject': response['subject'],
            'body': response['body'],
            'tone': self._analyze_tone(character_name),
            'generated_at': 'now',
            'fallback': True
        }
    
    def select_responding_character(self, email_content: str, context: str = "") -> str:
        """Select which character should respond based on email content and context"""
        
        # Simple logic for character selection
        # In a real implementation, this could be more sophisticated
        
        content_lower = email_content.lower()
        
        # Keywords that might indicate who should respond
        if any(word in content_lower for word in ['baby', 'zane', 'little one']):
            return 'Zane'
        elif any(word in content_lower for word in ['school', 'homework', 'learning']):
            return random.choice(['Gracie', 'Willa'])
        elif any(word in content_lower for word in ['responsible', 'taking care', 'helping']):
            return random.choice(['Cash', 'Willa'])
        else:
            # Default to rotating between the main characters
            return random.choice(['Gracie', 'Willa', 'Cash'])
    
    def get_all_characters(self) -> List[str]:
        """Get list of all character names"""
        return list(self.characters.keys())

