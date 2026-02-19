Below is a structured roadmap of **Swift**, **Vapor (API)**, and **SwiftUI** topics. Each topic has a **basic** and **advanced** set, with a **concrete example** for each. I kept examples compact but meaningful so you can study and extend them.

**Week-by-week Study Plan (10 weeks)**  
Week 1 — Swift basics: types, optionals, control flow; functions/closures; structs vs classes.  
Week 2 — Swift basics: protocols/extensions; Codable/JSON; error handling/Result.  
Week 3 — Swift advanced: generics + constraints; async/await + TaskGroup.  
Week 4 — Swift advanced: actors; property wrappers; Swift Package Manager modularization.  
Week 5 — Vapor basics: routing/controllers; decoding/encoding; middleware.  
Week 6 — Vapor basics: Fluent models/migrations; validation; plus JWT auth.  
Week 7 — Vapor advanced: service layer + DI; transactions; background jobs; pagination/filtering.  
Week 8 — SwiftUI basics: layout; state/bindings; lists/navigation; forms/validation; async loading.  
Week 9 — SwiftUI advanced: view models + observable state; theming; animations; components/modifiers; error/loading states.  
Week 10 — Integration/capstone: build a small app end‑to‑end (Vapor API + SwiftUI client), add tests, and polish performance.

**Swift (Basics)**  
1. Types, optionals, and control flow  
Explanation: Learn Swift's static typing and optional safety so you can model data and handle missing values without crashes.  
Example:
```swift
struct Position {
    let symbol: String
    let shares: Double
    let avgCost: Double?
}

func costBasis(_ position: Position) -> Double {
    guard let avg = position.avgCost, position.shares > 0 else { return 0 }
    return avg * position.shares
}
```

avgCost is optional, so guard unwraps it and ensures shares > 0 before calculating. If either is missing/invalid, the function returns 0.


2. Functions, closures, and higher‑order functions  
Explanation: Understand function syntax, closures, and collection transforms like map/filter/reduce to write concise data pipelines.  
Example:
```swift
let prices: [Double] = [101, 98, 105]
let returns = prices
    .dropFirst()
    .enumerated()
    .map { i, p in (p - prices[i]) / prices[i] }
let avgReturn = returns.reduce(0, +) / Double(returns.count)
```

dropFirst() skips the first price (no previous day).
enumerated() gives index + value.
map computes daily returns using current and previous prices.
reduce averages the returns.


3. Structs vs classes (value vs reference)  
Explanation: Know when data should copy on write (struct) versus share identity and mutation (class).  
Example:
```swift
struct Allocation { var weight: Double }
final class Portfolio { var allocation: Allocation }

var a = Allocation(weight: 0.3)
var b = a
b.weight = 0.5 // a unchanged

let p1 = Portfolio(allocation: a)
let p2 = p1
p2.allocation.weight = 0.9 // p1 changed
```

4. Protocols and extensions  
Explanation: Use protocols to define behavior and extensions to add reusable default implementations.  
Example:
```swift
protocol PnLComputing { func unrealized(price: Double) -> Double }
extension Position: PnLComputing {
    func unrealized(price: Double) -> Double {
        guard let avg = avgCost else { return 0 }
        return (price - avg) * shares
    }
}
```

A protocol defines a capability (unrealized).
An extension makes Position conform without changing the original type.


5. Codable and JSON parsing  
Explanation: Encode and decode API payloads safely using type‑safe models.  
Example:
```swift
struct Quote: Codable {
    let symbol: String
    let price: Double
}

let data = Data(#"{"symbol":"AAPL","price":197.2}"#.utf8)
let quote = try JSONDecoder().decode(Quote.self, from: data)
```

Codable allows automatic JSON decoding.
JSONDecoder turns raw JSON into a Swift Quote instance.

6. Error handling and Result  
Explanation: Model and propagate failures with `throws` and `Result` so error paths stay explicit.  
Example:
```swift
enum NetworkError: Error { case badStatus(Int) }

func parse(_ status: Int) throws {
    guard status == 200 else { throw NetworkError.badStatus(status) }
}
```

parse throws a custom error if the status isn’t 200.
Callers must handle or propagate the error.

**Swift (Advanced)**  
1. Generics + protocol constraints  
Explanation: Build reusable, type‑safe containers and algorithms with constrained generic types.  
Example:
```swift
protocol Identifier { associatedtype ID: Hashable; var id: ID { get } }

struct Store<T: Identifier> {
    private var items: [T.ID: T] = [:]
    mutating func upsert(_ item: T) { items[item.id] = item }
}
```

2. Concurrency (async/await + TaskGroup)  
Explanation: Structure asynchronous work and run tasks in parallel while keeping code readable.  
Example:
```swift
func fetchAll(symbols: [String]) async throws -> [Quote] {
    try await withThrowingTaskGroup(of: Quote.self) { group in
        for s in symbols { group.addTask { try await fetchQuote(s) } }
        return try await group.reduce(into: []) { $0.append($1) }
    }
}
```

3. Actors and thread safety  
Explanation: Protect shared mutable state and avoid data races with actor isolation.  
Example:
```swift
actor PriceCache {
    private var latest: [String: Double] = [:]
    func set(_ symbol: String, price: Double) { latest[symbol] = price }
    func get(_ symbol: String) -> Double? { latest[symbol] }
}
```

4. Property wrappers  
Explanation: Encapsulate repeated state logic (validation, clamping, persistence) in reusable wrappers.  
Example:
```swift
@propertyWrapper
struct Clamped {
    private var value: Double
    let range: ClosedRange<Double>
    var wrappedValue: Double {
        get { value }
        set { value = min(max(newValue, range.lowerBound), range.upperBound) }
    }
    init(wrappedValue: Double, _ range: ClosedRange<Double>) {
        self.range = range; self.value = wrappedValue
    }
}

struct Trade { @Clamped(0...1_000_000) var price: Double = 0 }
```

5. Swift Package Manager (modularization)  
Explanation: Split a project into modules for reuse, faster builds, and clearer boundaries.  
Example:
```swift
// In Package.swift
.target(name: "StockModels", dependencies: [])

// In API target
import StockModels
```

---

**Vapor (Basics)**  
1. Routing and controllers  
Explanation: Define endpoints and group related request handlers into clean, testable controllers.  
Example:
```swift
struct HealthController: RouteCollection {
    func boot(routes: any RoutesBuilder) throws {
        routes.get("health") { _ async in "ok" }
    }
}
```

2. Request decoding and response encoding  
Explanation: Decode JSON payloads into models and return typed responses with proper status codes.  
Example:
```swift
struct CreateStock: Content { let symbol: String; let shares: Double }

routes.post("stocks") { req async throws -> HTTPStatus in
    let payload = try req.content.decode(CreateStock.self)
    guard payload.shares > 0 else { throw Abort(.badRequest) }
    return .created
}
```

3. Middleware (logging or auth)  
Explanation: Apply cross‑cutting concerns like logging, auth, and request IDs consistently.  
Example:
```swift
struct RequestIDMiddleware: Middleware {
    func respond(to req: Request, chainingTo next: Responder) async throws -> Response {
        req.headers.add(name: "X-Request-Id", value: UUID().uuidString)
        return try await next.respond(to: req)
    }
}
```

4. Fluent models and migrations  
Explanation: Model database tables as Swift types and manage schema changes over time.  
Example:
```swift
final class Stock: Model, Content {
    static let schema = "stocks"
    @ID(key: .id) var id: UUID?
    @Field(key: "symbol") var symbol: String
    @Field(key: "shares") var shares: Double
}

struct CreateStock: AsyncMigration {
    func prepare(on db: Database) async throws {
        try await db.schema("stocks").id()
            .field("symbol", .string, .required)
            .field("shares", .double, .required)
            .create()
    }
}
```

5. Validation  
Explanation: Enforce input constraints early to keep invalid data out of your system.  
Example:
```swift
struct Register: Content, Validatable {
    let email: String
    let password: String
    static func validations(_ v: inout Validations) {
        v.add("email", as: String.self, is: .email)
        v.add("password", as: String.self, is: .count(8...))
    }
}
```

**Vapor (Advanced)**  
1. Auth with JWT  
Explanation: Secure APIs with stateless tokens for authentication and authorization.  
Example:
```swift
struct UserToken: Content { let userId: UUID; let exp: ExpirationClaim }
struct UserAuthenticator: AsyncJWTAuthenticator {
    func authenticate(jwt: UserToken, for req: Request) async throws {
        req.auth.login(jwt)
    }
}
```

2. Service layer + DI (Application storage)  
Explanation: Isolate external dependencies behind protocols and inject implementations for testability.  
Example:
```swift
protocol MarketDataService { func quote(_ s: String) async throws -> QuoteResponse }
extension Application {
    private struct Key: StorageKey { typealias Value = MarketDataService }
    var marketData: MarketDataService { get { storage[Key.self]! } set { storage[Key.self] = newValue } }
}
```

3. Transactions and consistency  
Explanation: Wrap multi‑step database operations so they succeed or roll back together.  
Example:
```swift
try await req.db.transaction { db in
    try await Transaction(...).save(on: db)
    try await Position(...).save(on: db)
}
```

4. Background jobs (Queues)  
Explanation: Move long‑running or scheduled work off the request thread for reliability.  
Example:
```swift
struct DailySyncJob: AsyncJob {
    func dequeue(_ context: QueueContext, _ payload: EmptyPayload) async throws {
        try await syncAllAccounts()
    }
}
```

5. Pagination and filtering  
Explanation: Scale list endpoints by paginating results and supporting flexible filters.  
Example:
```swift
let page = try await Stock.query(on: req.db)
    .filter(\.$symbol ~~ req.query[String.self, at: "q"] ?? "")
    .paginate(for: req)
```

---

**SwiftUI (Basics)**  
1. Views and layout (Stacks, spacing)  
Explanation: Compose UI hierarchies with stacks and modifiers for consistent layout.  
Example:
```swift
VStack(alignment: .leading, spacing: 8) {
    Text("Portfolio").font(.title2)
    Text("$124,580").font(.headline)
}
.padding()
```

2. State and bindings  
Explanation: Connect state to UI and enable two‑way updates with bindings.  
Example:
```swift
@State private var amount = 0.0

Slider(value: $amount, in: 0...1000)
Text("Amount: \(amount, specifier: "%.2f")")
```

3. Lists and navigation  
Explanation: Present collections and navigate to detail views using NavigationStack.  
Example:
```swift
NavigationStack {
    List(stocks) { stock in
        NavigationLink(stock.symbol) { StockDetail(stock: stock) }
    }
}
```

4. Forms and validation  
Explanation: Build user input flows and disable actions until data is valid.  
Example:
```swift
@State private var symbol = ""
Button("Save") { save() }
    .disabled(symbol.isEmpty)
```

5. Data loading with async/await  
Explanation: Fetch remote data asynchronously and update UI when results arrive.  
Example:
```swift
@State private var quote: Quote?

.task {
    quote = try? await api.quote(symbol: "AAPL")
}
```

**SwiftUI (Advanced)**  
1. View models + Observable state  
Explanation: Move business logic into view models to keep views simple and testable.  
Example:
```swift
@Observable final class PortfolioVM {
    var summary: PortfolioSummaryResponse?
    func load() async { summary = try? await api.summary() }
}
```

2. Theming (light/dark)  
Explanation: Centralize colors and styles to ensure consistent branding across the app.  
Example:
```swift
struct Theme {
    static let bg = Color("Background")
    static let accent = Color("Accent")
}
```

3. Animation and transitions  
Explanation: Use animations to communicate state changes and improve perceived responsiveness.  
Example:
```swift
withAnimation(.spring()) { expanded.toggle() }
```

4. Custom components + modifiers  
Explanation: Create reusable UI building blocks to reduce duplication and improve consistency.  
Example:
```swift
struct Card: ViewModifier {
    func body(content: Content) -> some View {
        content.padding().background(.thinMaterial).clipShape(RoundedRectangle(cornerRadius: 14))
    }
}
```

5. Error + loading states  
Explanation: Provide clear feedback when content is loading or something goes wrong.  
Example:
```swift
if isLoading { ProgressView() }
else if let error { Text(error.localizedDescription) }
else { ContentView() }
```

---

**Suggested Learning Order**
1. Swift basics → Codable → async/await  
2. Vapor routing + Fluent models  
3. SwiftUI layout + state  
4. Vapor auth + services  
5. SwiftUI networking + view models  
6. Advanced concurrency + performance tuning
