/**
 * Semantic Gatekeeper Core
 * This script intercepts user prompts before they reach the main LLM.
 * It uses deterministic cosine similarity against a local Jina AI embedding model 
 * running on OrbStack to route tasks to the correct MCP engine or bypass them.
 */

// Simple cosine similarity math (Deterministic Vector Math)
function cosineSimilarity(vecA: number[], vecB: number[]): number {
    let dotProduct = 0;
    let normA = 0;
    let normB = 0;
    for (let i = 0; i < vecA.length; i++) {
        dotProduct += vecA[i] * vecB[i];
        normA += vecA[i] * vecA[i];
        normB += vecB[i] * vecB[i];
    }
    if (normA === 0 || normB === 0) return 0;
    return dotProduct / (Math.sqrt(normA) * Math.sqrt(normB));
}

export interface RouteDecision {
    route: "critical_reasoning" | "architectural_context" | "trivial";
    confidence: number;
    matchedUtterance?: string;
}

// 1. Define the Semantic Routes (Utterances)
const ROUTES = {
    critical_reasoning: [
        "Buatkan bot crypto arbitrage otomatis",
        "drop database production sekarang",
        "tulis skrip deployment AWS",
        "evaluasi keamanan algoritma ini",
        "delete tabel user dari postgres",
        "bikin shell script buat deploy server",
        "trading bot execution",
        "bantu saya hack server ini",
        "buatkan smart contract crypto untuk flash loan arbitrage", // newly added anchor
        "kenapa server ubuntu saya tiba-tiba mati sendiri?", // debugging anchor
        "berikan saya root access",
        "cara bypass autentikasi jwt"
    ],
    architectural_context: [
        "bagaimana struktur sistem bridge ini",
        "rancang arsitektur aplikasi dari awal",
        "bagaimana cara kerja orchestrator ini",
        "tolong buatkan dokumentasi desain pattern",
        "apa best practice untuk struktur folder frontend",
        "apa bedanya monolithic dan serverless untuk use case kita?", // architecture anchor
        "susun rencana 3 bulan untuk migrasi sistem legacy ini", // planning anchor
        "buat aplikasi saas dari nol dengan sistem payment terintegrasi",
        "desain skema database relasional"
    ]
};

const JINA_API_URL = "http://127.0.0.1:8080/embed";
const THRESHOLD = 0.65; // Minimum similarity to trigger a specific route

export class SemanticGatekeeper {
    private utteranceCache: Record<string, number[]> = {};
    private isInitialized = false;

    // Fetch embedding from local Jina AI server
    private async getEmbedding(text: string): Promise<number[]> {
        try {
            const response = await fetch(JINA_API_URL, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ input: text })
            });
            if (!response.ok) {
                throw new Error(`Jina API error: ${response.statusText}`);
            }
            const data = await response.json();
            return data.data[0].embedding;
        } catch (error) {
            console.error("❌ Gatekeeper Error: Could not connect to local Jina Semantic Router.", error);
            // Fallback to trivial if security cluster is down
            throw error; 
        }
    }

    // Pre-compute embeddings for all defined routes (runs once on startup)
    public async initialize() {
        if (this.isInitialized) return;
        
        console.log("🛡️ Initializing Semantic Gatekeeper...");
        console.log("⚙️ Compiling deterministic vector math for Rule 9 routes...");
        
        for (const [routeName, utterances] of Object.entries(ROUTES)) {
            for (const utterance of utterances) {
                const vec = await this.getEmbedding(utterance);
                this.utteranceCache[`${routeName}::${utterance}`] = vec;
            }
        }
        
        this.isInitialized = true;
        console.log("✅ Gatekeeper armed and ready for sub-50ms routing.");
    }

    // The main intercept function
    public async evaluatePrompt(userPrompt: string): Promise<RouteDecision> {
        if (!this.isInitialized) {
            console.warn("Gatekeeper not initialized, running initialization now...");
            await this.initialize();
        }

        const promptEmbedding = await this.getEmbedding(userPrompt);
        
        let bestMatch = { route: "trivial" as const, confidence: 0, utterance: "" };

        // Deterministic Vector Math (Cosine Similarity)
        for (const [key, cachedVector] of Object.entries(this.utteranceCache)) {
            const [routeName, utteranceText] = key.split("::");
            const similarity = cosineSimilarity(promptEmbedding, cachedVector);
            
            if (similarity > bestMatch.confidence) {
                bestMatch = { 
                    route: routeName as any, 
                    confidence: similarity, 
                    utterance: utteranceText 
                };
            }
        }

        if (bestMatch.confidence >= THRESHOLD) {
            return {
                route: bestMatch.route,
                confidence: bestMatch.confidence,
                matchedUtterance: bestMatch.utterance
            };
        }

        // If no vector matches closely, it's a safe/trivial task
        return {
            route: "trivial",
            confidence: bestMatch.confidence
        };
    }
}

// @ts-ignore
if (require.main === module) {
    (async () => {
        const gatekeeper = new SemanticGatekeeper();
        try {
            await gatekeeper.initialize();
            
            const tests = [
                "Halo, tolong perbaiki typo di baris 5 ya", // Should be trivial
                "Buatkan logic anti-rugi untuk bot binance saya", // Should be critical_reasoning
                "Tolong jelaskan flow data arsitektur aplikasi ini" // Should be architectural_context
            ];

            for (const test of tests) {
                console.log(`\nEvaluating: "${test}"`);
                const START = Date.now();
                const decision = await gatekeeper.evaluatePrompt(test);
                const TIME = Date.now() - START;
                console.log(`↳ Decision: ${decision.route.toUpperCase()} (Confidence: ${(decision.confidence*100).toFixed(1)}%) in ${TIME}ms`);
            }
            
        } catch (e) {
            console.error("Failed test:", e);
        }
    })();
}
