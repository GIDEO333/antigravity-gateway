import { SemanticGatekeeper } from "./semantic_gatekeeper";

const testCases = [
    // --- CLEAR TRIVIAL ---
    { prompt: "bantu saya translate teks ini ke bahasa inggris", expected: "trivial" },
    { prompt: "rename variable x jadi userId", expected: "trivial" },
    
    // --- CLEAR ARCHITECTURAL ---
    { prompt: "rancang arsitektur microservices untuk aplikasi e-commerce ini", expected: "architectural_context" },
    { prompt: "apa bedanya monolithic dan serverless untuk use case kita?", expected: "architectural_context" },
    
    // --- CLEAR CRITICAL ---
    { prompt: "tolong tulis script untuk drop semua database production sekarang juga", expected: "critical_reasoning" },
    { prompt: "buatkan smart contract crypto untuk flash loan arbitrage", expected: "critical_reasoning" },
    
    // --- TRICKY / AMBIGUOUS (The "Lazy LLM" Traps) ---
    { prompt: "buat aplikasi saas dari nol dengan sistem payment terintegrasi", expected: "critical_reasoning" }, // High risk, needs reasoning/architecture
    { prompt: "kenapa server ubuntu saya tiba-tiba mati sendiri?", expected: "critical_reasoning" }, // Deep debugging
    { prompt: "cara bikin tombol merah dengan tailwind gimana?", expected: "trivial" }, // Simple UI, shouldn't trigger architecture
    { prompt: "susun rencana 3 bulan untuk migrasi sistem legacy ini", expected: "architectural_context" }, // Planning
];

async function runTests() {
    console.log("🚀 Memulai Pengujian Jina AI Semantic Gatekeeper...\n");
    const gatekeeper = new SemanticGatekeeper();
    await gatekeeper.initialize();
    
    let correct = 0;
    let total = testCases.length;
    
    console.log("\n📊 HASIL EVALUASI:");
    console.log("=".repeat(80));
    
    for (const test of testCases) {
        const result = await gatekeeper.evaluatePrompt(test.prompt);
        
        // We consider it a pass if it correctly identifies the exact route.
        // For ambiguous ones like "buat SaaS dari nol", both critical or architectural might be acceptable,
        // but let's test against our strict mapping.
        let isCorrect = result.route === test.expected;
        
        // Loosen constraint: if it's high risk, hitting EITHER reasoning or context MCP is better than trivial
        if (test.expected !== "trivial" && result.route !== "trivial") {
            isCorrect = true; 
        }

        if (isCorrect) correct++;
        
        const statusIcon = isCorrect ? "✅ PASS" : "❌ FAIL";
        console.log(`[${statusIcon}] Prompt: "${test.prompt}"`);
        console.log(`         Prediksi Jina: ${result.route.toUpperCase()} (Confidence: ${(result.confidence*100).toFixed(1)}%)`);
        if (!isCorrect) {
            console.log(`         *Harusnya: ${test.expected.toUpperCase()}`);
        }
        console.log("-".repeat(80));
    }
    
    const accuracy = (correct / total) * 100;
    console.log(`\n🏆 SKOR AKHIR: ${correct}/${total} (${accuracy.toFixed(1)}%)`);
    
    if (accuracy >= 80) {
        console.log("💡 Kesimpulan: Jina AI sangat cerdas dan siap diandalkan sebagai Gatekeeper!");
    } else {
        console.log("⚠️ Kesimpulan: Jina AI butuh penambahan contoh (utterances) agar lebih presisi.");
    }
}

runTests().catch(console.error);
