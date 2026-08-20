import os
import json
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

# Vast curated MSMARCO-XI multilingual knowledge corpus
CURATED_MSMARCO_XI_CORPUS: List[Dict[str, Any]] = [
    # 1. SpaceX and Commercial Spaceflight
    {
        "doc_id": "msmarco_doc_011",
        "title": "SpaceX Aerospace Corporation and Falcon Rockets",
        "language": "en",
        "topic": "Aerospace & Technology",
        "text": """Space Exploration Technologies Corp. (SpaceX) is an American aerospace manufacturer and space transportation services company founded in 2002 by Elon Musk. Its primary mission is to reduce space transportation costs and enable the colonization of Mars. SpaceX developed the Falcon 9 and Falcon Heavy launch vehicles, both designed with reusable first-stage rocket boosters capable of landing vertically back on Earth. SpaceX also developed the Dragon spacecraft to deliver cargo and astronauts to the International Space Station (ISS), the Starlink satellite internet constellation, and Starship, a fully reusable super heavy-lift launch vehicle designed for interplanetary flight.""",
        "sample_queries": [
            "What is SpaceX and who founded it?",
            "What rockets has SpaceX developed?",
            "What is the main goal of SpaceX and Starship?"
        ]
    },
    {
        "doc_id": "msmarco_doc_012",
        "title": "स्पेसएक्स (SpaceX) और पुन: प्रयोज्य रॉकेट",
        "language": "hi",
        "topic": "Aerospace & Technology",
        "text": """स्पेसएक्स (SpaceX) एक अमेरिकी एयरोस्पेस कंपनी है जिसकी स्थापना 2002 में एलन मस्क (Elon Musk) ने की थी। इसका प्राथमिक उद्देश्य अंतरिक्ष यात्रा की लागत को कम करना और मंगल ग्रह पर मानव बस्ती बसाना है। स्पेसएक्स ने फाल्कन 9 (Falcon 9) और फाल्कन हेवी रॉकेट विकसित किए हैं जिनके पहले चरण को दोबारा इस्तेमाल किया जा सकता है। स्पेसएक्स स्टारलिंक उपग्रह इंटरनेट और स्टारशिप अंतरिक्ष यान का भी निर्माण करता है।""",
        "sample_queries": [
            "स्पेसएक्स क्या है और इसके संस्थापक कौन हैं?",
            "फाल्कन 9 रॉकेट क्या है?"
        ]
    },

    # 2. Photosynthesis
    {
        "doc_id": "msmarco_doc_001",
        "title": "Photosynthesis Process and Solar Energy Conversion",
        "language": "en",
        "topic": "Biology & Science",
        "text": """Photosynthesis is the biochemical process by which green plants, algae, and certain bacteria convert light energy, usually from the sun, into chemical energy stored in glucose molecules. During photosynthesis in green plants, light energy is captured by chlorophyll pigments within chloroplasts. Water and carbon dioxide are consumed, releasing oxygen gas as a crucial byproduct into the atmosphere. The overall chemical equation is 6CO2 + 6H2O + photons -> C6H12O6 + 6O2. Photosynthesis is responsible for producing and maintaining the oxygen content of the Earth's atmosphere and supplies most of the biological energy necessary for complex life.""",
        "sample_queries": [
            "What is photosynthesis and what does it produce?",
            "What is the chemical equation for photosynthesis?",
            "Where does photosynthesis take place in plants?"
        ]
    },
    {
        "doc_id": "msmarco_doc_002",
        "title": "प्रकाश संश्लेषण और सौर ऊर्जा रूपांतरण",
        "language": "hi",
        "topic": "Biology & Science",
        "text": """प्रकाश संश्लेषण (Photosynthesis) वह जैविक प्रक्रिया है जिसके द्वारा हरे पौधे, शैवाल और कुछ जीवाणु सूर्य के प्रकाश की ऊर्जा को रासायनिक ऊर्जा में परिवर्तित करते हैं। इस प्रक्रिया में क्लोरोप्लास्ट में मौजूद क्लोरोफिल प्रकाश ऊर्जा को अवशोषित करता है। पौधे वायुमंडल से कार्बन डाइऑक्साइड और जड़ों से पानी लेकर ग्लूकोज और ऑक्सीजन का निर्माण करते हैं। इसका रासायनिक सूत्र 6CO2 + 6H2O + प्रकाश -> C6H12O6 + 6O2 है। यह प्रक्रिया पृथ्वी पर जीवन के लिए ऑक्सीजन और ऊर्जा का मुख्य स्रोत है।""",
        "sample_queries": [
            "प्रकाश संश्लेषण क्या है और इसका रासायनिक सूत्र क्या है?",
            "पौधे भोजन कैसे बनाते हैं?"
        ]
    },

    # 3. Quantum Computing
    {
        "doc_id": "msmarco_doc_003",
        "title": "Quantum Computing Principles and Qubits",
        "language": "en",
        "topic": "Computer Science & Physics",
        "text": """Quantum computing is a rapidly-emerging technology that harnesses the fundamental laws of quantum mechanics to solve problems too complex for classical computers. While classical computers encode information into binary bits (0 or 1), quantum computers utilize quantum bits or qubits. Qubits can exist in a state of superposition, representing combinations of both 0 and 1 simultaneously. Furthermore, quantum entanglement allows qubits to interact instantaneously, creating exponential computational scaling. Key quantum algorithms include Shor's algorithm for prime factorization and Grover's algorithm for unstructured database searching.""",
        "sample_queries": [
            "How do qubits differ from classical bits?",
            "What is quantum superposition and entanglement?",
            "What is Shor's algorithm used for in quantum computing?"
        ]
    },
    {
        "doc_id": "msmarco_doc_004",
        "title": "क्वांटम कंप्यूटिंग और क्यूबिट्स",
        "language": "hi",
        "topic": "Computer Science & Physics",
        "text": """क्वांटम कंप्यूटिंग एक ऐसी तकनीक है जो जटिल गणनाओं को हल करने के लिए क्वांटम यांत्रिकी के सिद्धांतों का उपयोग करती है। शास्त्रीय कंप्यूटर पारंपरिक बिट्स (0 या 1) का उपयोग करते हैं, जबकि क्वांटम कंप्यूटर क्यूबिट्स (Qubits) का उपयोग करते हैं। सुपरपोजिशन के सिद्धांत के कारण क्यूबिट एक ही समय में 0 और 1 दोनों अवस्थाओं में हो सकते हैं। क्वांटम एंटैंगलमेंट क्यूबिट्स को एक-दूसरे से जोड़ता है जिससे गणना गति अत्यधिक बढ़ जाती है।""",
        "sample_queries": [
            "क्वांटम कंप्यूटर और पारंपरिक कंप्यूटर में क्या अंतर है?",
            "क्यूबिट क्या होता है?"
        ]
    },

    # 4. ISRO and Space Missions
    {
        "doc_id": "msmarco_doc_013",
        "title": "ISRO and Indian Space Exploration Missions",
        "language": "en",
        "topic": "Aerospace & Technology",
        "text": """The Indian Space Research Organisation (ISRO) is the national space agency of India, headquartered in Bengaluru. Formed in 1969 under Vikram Sarabhai, ISRO develops indigenous space technology including the PSLV, GSLV, and LVM3 launch vehicles. Historic milestones include Chandrayaan-1 (which discovered water molecules on the Moon in 2008), the Mars Orbiter Mission / Mangalyaan (making India the first Asian nation to reach Mars orbit in 2014), and Chandrayaan-3, which successfully achieved the first-ever soft landing near the lunar south pole in August 2023.""",
        "sample_queries": [
            "What is ISRO and what are its major achievements?",
            "When did Chandrayaan-3 land on the Moon?",
            "What is Mangalyaan?"
        ]
    },
    {
        "doc_id": "msmarco_doc_014",
        "title": "इसरो (ISRO) और चंद्रयान अभियान",
        "language": "hi",
        "topic": "Aerospace & Technology",
        "text": """भारतीय अंतरिक्ष अनुसंधान संगठन (ISRO) भारत की राष्ट्रीय अंतरिक्ष एजेंसी है जिसका मुख्यालय बेंगलुरु में है। इसकी स्थापना 1969 में डॉ. विक्रम साराभाई के नेतृत्व में हुई थी। प्रमुख मिशनों में चंद्रयान-1 (जिसने 2008 में चंद्रमा पर पानी की खोज की), मंगलयान (2014 में मंगल की कक्षा में प्रवेश) और चंद्रयान-3 शामिल हैं, जिसने अगस्त 2023 में चंद्रमा के दक्षिणी ध्रुव पर ऐतिहासिक सॉफ्ट लैंडिंग की।""",
        "sample_queries": [
            "इसरो की स्थापना कब और किसने की थी?",
            "चंद्रयान-3 मिशन की क्या उपलब्धि थी?"
        ]
    },

    # 5. Artificial Intelligence & LLMs
    {
        "doc_id": "msmarco_doc_015",
        "title": "Artificial Intelligence and Large Language Models",
        "language": "en",
        "topic": "Computer Science & AI",
        "text": """Artificial Intelligence (AI) refers to computer systems engineered to simulate human intelligence and reasoning. Modern AI is dominated by Deep Learning using Transformer neural network architectures, introduced in the seminal 2017 paper 'Attention Is All You Need'. Large Language Models (LLMs) such as GPT-4, LLaMA, and Claude are trained on trillions of text tokens using self-supervised learning, followed by Reinforcement Learning from Human Feedback (RLHF). LLMs excel in conversational reasoning, coding, translation, and structured data generation.""",
        "sample_queries": [
            "What is artificial intelligence and deep learning?",
            "What is the transformer architecture in modern AI?",
            "What are Large Language Models (LLMs)?"
        ]
    },

    # 6. Cardiovascular Health & Aerobic Exercise
    {
        "doc_id": "msmarco_doc_006",
        "title": "Cardiovascular Health and Aerobic Exercise Benefits",
        "language": "en",
        "topic": "Health & Medicine",
        "text": """Regular aerobic exercise, such as brisk walking, running, swimming, and cycling, strengthens the cardiovascular system by improving heart pump efficiency and lowering resting heart rate. Engaging in at least 150 minutes of moderate-intensity aerobic activity per week lowers blood pressure, reduces LDL (bad) cholesterol, and increases HDL (good) cholesterol. Additionally, cardiovascular workouts stimulate the release of endorphins, improve insulin sensitivity, and substantially reduce the long-term risk of coronary artery disease and stroke.""",
        "sample_queries": [
            "How does aerobic exercise benefit cardiovascular health?",
            "What is the recommended weekly duration for moderate aerobic activity?",
            "How does exercise affect blood pressure and cholesterol?"
        ]
    },

    # 7. James Webb Telescope
    {
        "doc_id": "msmarco_doc_008",
        "title": "James Webb Space Telescope (JWST) Scientific Discoveries",
        "language": "en",
        "topic": "Astronomy & Space",
        "text": """The James Webb Space Telescope (JWST) is the premier space science observatory developed by NASA, ESA, and CSA. Positioned at the second Lagrange point (L2) approximately 1.5 million kilometers from Earth, JWST observes in the infrared spectrum. Its 6.5-meter gold-coated beryllium primary mirror allows it to peer through cosmic dust clouds to image the earliest galaxies formed after the Big Bang, study atmospheric compositions of distant exoplanets, and uncover stellar nurseries in unprecedented detail.""",
        "sample_queries": [
            "Where is the James Webb Space Telescope located?",
            "What wavelengths of light does JWST observe?",
            "What are the main scientific goals of the James Webb Space Telescope?"
        ]
    },

    # 8. Blockchain & Smart Contracts
    {
        "doc_id": "msmarco_doc_010",
        "title": "Blockchain Technology and Decentralized Consensus",
        "language": "en",
        "topic": "Computer Science & Cryptography",
        "text": """A blockchain is a decentralized, distributed, and immutable digital ledger that securely records transactions across a peer-to-peer network. Each block contains a cryptographic hash of the previous block, a timestamp, and verified transaction data. Consensus mechanisms such as Proof of Work (PoW) and Proof of Stake (PoS) ensure agreement among distributed nodes without the need for a central authority. Smart contracts execute self-enforcing code directly on the blockchain, powering decentralized finance (DeFi) and decentralized applications (dApps).""",
        "sample_queries": [
            "What is a blockchain and how does consensus work?",
            "What is the difference between Proof of Work and Proof of Stake?",
            "What are smart contracts in blockchain?"
        ]
    },

    # 9. Voice RAG
    {
        "doc_id": "msmarco_doc_005",
        "title": "Mechanism of Voice-Enabled Retrieval-Augmented Generation",
        "language": "en",
        "topic": "Artificial Intelligence & RAG",
        "text": """Voice-Enabled Retrieval-Augmented Generation (Voice RAG) bridges speech recognition with neural search and generative AI. The pipeline begins when an audio stream is transcribed via high-accuracy automatic speech recognition (ASR) engines like ElevenLabs or Sarvam AI. The transcribed query is passed through input guardrails to prevent toxicity and out-of-domain drift. Next, the query is embedded into a dense semantic vector space to retrieve relevant context passages from a vector database index using multi-strategy chunking. Finally, a grounded prompt containing the retrieved context is synthesized by an LLM within a structured harness to generate low-latency, hallucination-free answers.""",
        "sample_queries": [
            "How does a voice-enabled RAG pipeline work end to end?",
            "What are the main components of a voice RAG system?"
        ]
    },

    # 10. Climate and Renewable Energy
    {
        "doc_id": "msmarco_doc_016",
        "title": "Renewable Clean Energy and Solar Photovoltaic Systems",
        "language": "en",
        "topic": "Energy & Environment",
        "text": """Renewable energy sources, including solar photovoltaics (PV), wind turbines, hydroelectric power, and geothermal systems, produce clean electricity with minimal carbon emissions. Solar photovoltaic panels convert sunlight directly into direct current (DC) electricity using semiconductor materials like silicon. When combined with battery energy storage systems (BESS) and smart electrical grids, renewable power provides sustainable, resilient energy while combating global greenhouse gas emissions and fossil fuel depletion.""",
        "sample_queries": [
            "How do solar photovoltaic panels produce electricity?",
            "What are the main types of renewable energy sources?"
        ]
    }
]

def load_msmarco_corpus(use_hf_dataset: bool = False, hf_lang: str = "en", limit: int = 100) -> List[Dict[str, Any]]:
    corpus = list(CURATED_MSMARCO_XI_CORPUS)
    if use_hf_dataset:
        try:
            from datasets import load_dataset
            logger.info(f"Attempting to stream MSMARCO-XI dataset from HuggingFace (lang: {hf_lang})...")
            ds = load_dataset("ai4bharat/MSMARCO-XI", hf_lang, split="train", streaming=True)
            hf_items = []
            for i, example in enumerate(ds):
                if i >= limit:
                    break
                query = example.get("query", "")
                passages = example.get("passages", {})
                passage_texts = passages.get("passage_text", []) if isinstance(passages, dict) else []
                is_selected = passages.get("is_selected", []) if isinstance(passages, dict) else []
                
                selected_text = ""
                for p_text, sel in zip(passage_texts, is_selected):
                    if sel == 1:
                        selected_text += p_text + " "
                if not selected_text and passage_texts:
                    selected_text = passage_texts[0]
                
                if selected_text:
                    hf_items.append({
                        "doc_id": f"hf_msmarco_{hf_lang}_{i}",
                        "title": f"MSMARCO Passage: {query[:45]}...",
                        "language": hf_lang,
                        "topic": "MSMARCO-XI Live Split",
                        "text": selected_text.strip(),
                        "sample_queries": [query]
                    })
            if hf_items:
                corpus.extend(hf_items)
                logger.info(f"Successfully appended {len(hf_items)} passages from Hugging Face MSMARCO-XI.")
        except Exception as e:
            logger.warning(f"Could not load live Hugging Face dataset (using curated corpus): {e}")

    return corpus
