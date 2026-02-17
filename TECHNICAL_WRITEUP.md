# AI-Powered Product Discovery for Edible Arrangements
## Technical Assessment Write-Up

### Executive Summary

This proof-of-concept implements an AI-assisted product discovery experience that helps customers navigate Edible Arrangements' catalog through natural conversation. The solution uses GPT-4 to understand user intent, searches the product catalog intelligently, and provides personalized recommendations while maintaining strict guardrails to prevent hallucinations and preserve user trust.

---

### Approach & Architecture

#### System Design

The solution follows a modular architecture with three core components:

1. **Backend API (FastAPI)**: RESTful API handling chat interactions, product searches, and comparisons
2. **AI Service Layer**: GPT-4-powered conversation engine with structured prompts and context management
3. **Frontend (Vanilla JS)**: Modern, responsive chat interface with real-time product display

#### Key Design Decisions

**1. Conversational Interface Over Traditional Search**
Rather than a simple search box, I chose a chatbot interface because:
- Customers often don't know exact product names ("something for a birthday")
- Natural language allows for preference discovery (budget, occasion, recipient)
- Creates a guided experience that builds confidence

**2. Two-Stage AI Processing**
- **Stage 1 (GPT-3.5-turbo)**: Keyword extraction from user messages - fast and cost-effective
- **Stage 2 (GPT-4)**: Product discovery conversation - higher reasoning quality for complex queries

**3. Strict Hallucination Prevention**
- System prompt explicitly forbids making up product information
- Product data is injected into prompts with clear delimiters
- AI is instructed to acknowledge uncertainty rather than guess
- Only products from API responses are referenced

**4. Context-Aware Recommendations**
- Maintains conversation history to understand evolving preferences
- Tracks search history to avoid repetitive suggestions
- Uses extracted preferences (budget, occasion) to filter recommendations

---

### Core Functionality

#### Product Discovery Flow

1. **User Intent Capture**: User types natural language query (e.g., "I need a birthday gift under $50")
2. **Keyword Extraction**: Lightweight LLM extracts search terms from message
3. **Product Search**: Multiple keyword searches are performed and results deduplicated
4. **AI Analysis**: GPT-4 analyzes products in context of user's stated needs
5. **Response Generation**: AI provides recommendations with explanations, asking clarifying questions when needed
6. **Product Display**: Top 5 products shown in card format with key details

#### Advanced Features

- **Product Comparison**: Users can request comparisons between specific products
- **Clarifying Questions**: AI asks follow-ups when preferences are ambiguous
- **Progressive Disclosure**: Starts with questions, then provides recommendations as context builds
- **Graceful Degradation**: Handles API errors and missing data gracefully

---

### AI System Design

#### Prompt Engineering Strategy

The system uses a multi-layered prompt structure:

**System Prompt** (Foundation):
- Defines role and boundaries clearly
- Emphasizes trust and accuracy over sales
- Explicitly forbids hallucination
- Sets appropriate tone (helpful, not pushy)

**Context Injection**:
- Product data formatted clearly with delimiters
- Conversation history included for continuity
- User preferences extracted and highlighted

**Response Constraints**:
- Temperature: 0.7 (balanced creativity/consistency)
- Max tokens: 500 (concise, focused responses)
- Structured output format for parsing

#### Guardrails Implementation

1. **Data Validation**: Only products from API responses are used
2. **Uncertainty Handling**: AI explicitly states when information is unavailable
3. **Source Attribution**: Product IDs and metadata preserved for verification
4. **Error Boundaries**: Graceful fallbacks when API calls fail
5. **User Autonomy**: AI knows when to step back and let users decide

#### Model Selection Rationale

- **GPT-4 for Main Conversation**: Superior reasoning for complex queries, better instruction following, reduced hallucination risk
- **GPT-3.5-turbo for Keyword Extraction**: Cost-effective for simple classification task
- **Trade-off**: Higher cost (~$0.03/request) but better user experience and trust

---

### User Experience Design

#### Primary User Persona

**"The Uncertain Shopper"** - Someone who:
- Knows they need a gift but isn't sure what
- Values guidance and reassurance
- Wants to make the right choice without overwhelming options
- Appreciates personalized recommendations

#### UX Principles Applied

1. **Progressive Disclosure**: Start with questions, reveal products as context builds
2. **Visual Hierarchy**: Products displayed in cards with clear pricing and descriptions
3. **Conversational Flow**: Natural back-and-forth, not rigid Q&A
4. **Trust Indicators**: Clear product IDs, accurate information, no hard selling
5. **Mobile-First**: Responsive design works on all devices

#### When AI Steps Back

The system is designed to recognize when to:
- Stop asking questions and show products
- Acknowledge when user preferences are clear
- Provide options without pushing a single choice
- Let users browse independently after initial guidance

---

### Business Alignment

#### Addressing Core Problems

1. **"Don't know where to start"**: AI asks clarifying questions to understand needs
2. **"Struggle to compare similar items"**: Built-in comparison feature with AI analysis
3. **"Abandon sessions"**: Guided experience builds confidence, reduces decision paralysis

#### Trust & Safety

- No fabricated product claims
- Transparent about limitations
- Respects user autonomy
- Provides verifiable product information

#### Measurable Outcomes (Future)

- Conversion rate improvement
- Average session time
- Cart abandonment reduction
- Customer satisfaction scores

---

### Technical Implementation Details

#### API Integration

- Robust error handling for network issues
- Timeout protection (10s)
- Response structure normalization (handles varying API formats)
- Product deduplication by ID

#### Conversation Management

- Maintains last 6 messages for context
- Extracts and stores user preferences
- Tracks search history to avoid repetition
- State management for multi-turn conversations

#### Frontend Architecture

- Vanilla JavaScript (no framework dependencies)
- Real-time chat interface with smooth animations
- Product cards with hover effects
- Responsive grid layout
- Loading states and error handling

---

### Next Steps & Improvements

#### Before Production Launch

1. **Enhanced Product Data Processing**
   - Parse and structure product metadata more robustly
   - Extract key features (size, contents, occasion tags)
   - Build product embeddings for semantic search

2. **Improved Context Management**
   - Persistent conversation storage (database)
   - User preference profiles
   - Search result caching to reduce API calls

3. **Advanced AI Features**
   - Multi-product comparison with side-by-side view
   - Price range filtering
   - Occasion-based recommendations (birthday, anniversary, etc.)
   - "Similar products" suggestions

4. **Trust & Safety Enhancements**
   - Fact-checking layer for product claims
   - User feedback mechanism ("Was this helpful?")
   - A/B testing framework for prompt variations
   - Monitoring for hallucination incidents

5. **Performance Optimization**
   - Implement response streaming for faster perceived latency
   - Cache frequent searches
   - Use cheaper models where appropriate (keyword extraction already does this)
   - Batch API calls when possible

6. **Analytics & Measurement**
   - Track conversation flows
   - Measure recommendation accuracy
   - Monitor user satisfaction
   - A/B test different AI personalities/approaches

7. **Cost Optimization**
   - Implement conversation summarization to reduce token usage
   - Use GPT-3.5 for simpler queries, GPT-4 for complex ones
   - Cache common responses
   - Set usage limits and budgets

8. **Accessibility & Inclusivity**
   - Screen reader support
   - Keyboard navigation
   - Multiple language support
   - Clear error messages

#### Long-Term Vision

- Integration with Edible Arrangements' full product catalog
- Personalization based on purchase history
- Voice interface support
- Integration with checkout flow
- Social proof integration (reviews, ratings)

---

### Conclusion

This POC demonstrates a thoughtful approach to AI-powered product discovery that balances helpfulness with trust. The system uses advanced LLM capabilities while maintaining strict guardrails to prevent misinformation. The conversational interface addresses the core user problems while respecting user autonomy and building confidence in purchase decisions.

The modular architecture allows for iterative improvement, and the design choices prioritize user trust and business goals. With the suggested enhancements, this system could significantly improve the customer experience on Edible Arrangements' platform.

---

**Technology Stack**: FastAPI, OpenAI GPT-4, Vanilla JavaScript, HTML/CSS  
**Development Time**: ~4 hours  
**Key Innovation**: Two-stage AI processing with strict hallucination prevention

