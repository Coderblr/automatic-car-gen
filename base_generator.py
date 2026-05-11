from faker import Faker
import random
import hashlib
import time
from generators.ai_generator import generate_ai_text, get_banking_remark_prompt, get_decision_text_prompt, get_banking_narrative_prompt

fake = Faker(['en_IN', 'en_US'])

class DataGenerator:
    def __init__(self, shared_state=None):
        self.shared_state = shared_state or {}
        self.ai_cache = {}

    def generate_value(self, column_name, base_type, length):
        col = column_name.upper()
        
        # Referential Integrity: Check if we have a generated value for this ID in the same row context
        # In a real system, you might want to link across tables. 
        # For simplicity, we'll use the shared_state to store values for keys like ACCOUNTID.
        
        if "ACCOUNTID" in col or "CIF" in col or "COLLATERAL_NUMBER" in col:
            if col in self.shared_state:
                return self.shared_state[col]
        
        # Specific Banking Fields
        if "ACCOUNTID" in col:
            val = "".join([str(random.randint(0, 9)) for _ in range(min(length, 12))])
            self.shared_state[col] = val
            return val
            
        if "CIF" in col:
            val = "".join([str(random.randint(0, 9)) for _ in range(min(length, 11))])
            self.shared_state[col] = val
            return val

        if "LMS_ACCOUNT_NUMBER" in col or "LOS_ACCOUNT_NUMBER" in col:
            return "".join([str(random.randint(0, 9)) for _ in range(min(length, 18))])

        if "USERNAME" in col or "DECISION_BY" in col:
            return fake.user_name()[:length]

        if "ADVOCATE_NAME" in col or "VALUER_NAME" in col:
            return fake.name()[:length]

        if "REMARKS" in col or "COMMENT" in col or "NARRATIVE" in col or "DECISION_TEXT" in col:
            # Use AI if possible, otherwise Faker
            prompt = get_banking_remark_prompt() if "REMARK" in col else get_decision_text_prompt()
            return self._get_ai_or_fake(col, prompt, length)

        if "SANCTION" in col:
            return self._get_ai_or_fake(col, get_decision_text_prompt(), length)

        if col == "IUD_INDICATOR":
            return random.choice(['I', 'U', 'D'])

        if "HASH_VALUE" in col:
            return hashlib.sha256(str(time.time()).encode()).hexdigest()[:length]

        if "STG_BATCH_ID" in col:
            return str(random.randint(1000, 9999))

        if "STG_SOURCE_SYSTEM" in col:
            return random.choice(['AGRILMS', 'AGRILOS', 'CBS', 'LOS'])

        # General Oracle Types
        if base_type == "VARCHAR2" or base_type == "VARCHAR":
            return fake.sentence(nb_words=3)[:length]
        
        if base_type == "NUMBER":
            # For banking security values, return realistic large numbers
            if "VALUE" in col or "AMOUNT" in col:
                return round(random.uniform(100000, 10000000), 2)
            return random.randint(1, 10000)

        if base_type == "DATE":
            return fake.date_this_decade().strftime('%Y-%m-%d')

        if base_type == "TIMESTAMP":
            return fake.date_time_this_decade().strftime('%Y-%m-%d %H:%M:%S.%f')[:23]

        return fake.word()[:length]

    def _get_ai_or_fake(self, col_key, prompt, length):
        # AI Cache to avoid redundant calls for similar fields
        if col_key not in self.ai_cache:
            ai_val = generate_ai_text(prompt)
            if "AI_GENERATION_DISABLED" in ai_val or "Error" in ai_val:
                self.ai_cache[col_key] = fake.sentence()[:length]
            else:
                self.ai_cache[col_key] = ai_val[:length]
        
        # Add some variety so not every row is identical for the same column type
        # In a real app, you'd generate a pool of AI responses.
        return self.ai_cache[col_key]
