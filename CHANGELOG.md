# Changelog

## [2.2.0](https://github.com/nicsuzor/academicOps/compare/v2.1.0...v2.2.0) (2026-12-29)


### Features

* check important facts before costly runs, and make the claim check reach its checker ([#3997](https://github.com/nicsuzor/academicOps/issues/3997)) ([7ccb5d7](https://github.com/nicsuzor/academicOps/commit/7ccb5d73ab807761e25c6362f8e522a4f7941f4e))
* **ida-hooks:** ship standalone outbound claim-check hooks and simplify ida-telegram ([2d4af04](https://github.com/nicsuzor/academicOps/commit/2d4af0497c7f32270079d48bb9adb7eb226992df))
* **ida:** restore self-contained reply rule in rewrite skill and ida agent (ADR 0024) ([a204123](https://github.com/nicsuzor/academicOps/commit/a204123ea382bfe429980a0f1db48668f518759e))


### Bug Fixes

* **hooks:** read each hook setting from one variable, with no fallbacks ([#3995](https://github.com/nicsuzor/academicOps/issues/3995)) ([0291b35](https://github.com/nicsuzor/academicOps/commit/0291b355dec2668b68ca77d916c856b396ce5bb4))
* **ida-hooks:** address Step 10 review findings on manifest, table extraction, and agy Stop ([bcf495d](https://github.com/nicsuzor/academicOps/commit/bcf495df225437d17aebaf9dce51100ed8b8b311))


### Code Refactoring

* **test:** trim pre-v2 tests to the ADR 0026 necessity bar ([#3990](https://github.com/nicsuzor/academicOps/issues/3990)) ([ab03605](https://github.com/nicsuzor/academicOps/commit/ab03605f98f7a7172bb90f9ab19d23a1252b64c4))


### Documentation

* **adr:** propose ADR 0024 restoring self-contained replies in ida rewrite skill ([916213c](https://github.com/nicsuzor/academicOps/commit/916213ca914f5fb28de532600d2ee0d80caf8d44))
* **adr:** propose ADR 0027 standalone ida-hooks outbound claim-check plugin ([6d06aff](https://github.com/nicsuzor/academicOps/commit/6d06aff903f5570a2b66a08c6e335fff4bc34cff))
* **craft:** codify empirical instruction-authoring lessons ([156bff0](https://github.com/nicsuzor/academicOps/commit/156bff030f6b8ddd8d121979cd7ecd26b1c5b9ca))
* **readme:** correct the GitHub Actions tracing row ([1060e77](https://github.com/nicsuzor/academicOps/commit/1060e77beb7d1bd6abfd397aef97c11a34a86321))
* **readme:** correct why bare polecat workers send no traces ([8e8d106](https://github.com/nicsuzor/academicOps/commit/8e8d106baf669c0c72dc6b217cd1a1fd1f55b923))
* **readme:** record tracing coverage by surface ([b3d0187](https://github.com/nicsuzor/academicOps/commit/b3d018750678316de211bd96fe0a253f9e22ffb7))
* **rules:** set the necessity bar for tests (ADR 0026) ([fe522b7](https://github.com/nicsuzor/academicOps/commit/fe522b78a28817bd08d5e0049b8b5849b193a049))
* **specs:** align v2 decision records 0010-0023 with MADR practices ([5228e46](https://github.com/nicsuzor/academicOps/commit/5228e46453be0a3b7f443d0f6e57d51362e81f59))
* **specs:** answer the full review of the record and test practices ([b9f43ee](https://github.com/nicsuzor/academicOps/commit/b9f43ee0b503acf9ede3fc957e6dd625961e2784))
* **specs:** apply the re-review's two wording points to records 0022 and 0026 ([274a7c1](https://github.com/nicsuzor/academicOps/commit/274a7c1e66aabe406973fc3ec273853a52488ff4))
* **specs:** apply the step 6 reviewer's wording points to 0025 and 0026 ([69340f1](https://github.com/nicsuzor/academicOps/commit/69340f1f5bed0d2d4ceb334b85834c0f6073eb43))
* **specs:** bring decision records into line with the test trim and current dev ([ab9e06a](https://github.com/nicsuzor/academicOps/commit/ab9e06a63f5607931e13af98230ed13e9cbc0f72))
* **specs:** keep each decision record as the standing decision (ADR 0025) ([b0c69d4](https://github.com/nicsuzor/academicOps/commit/b0c69d45b95dc74375340ea78047edb140d99dc2))
* **specs:** record decisions 0025 (record upkeep) and 0026 (test necessity bar) ([227e21c](https://github.com/nicsuzor/academicOps/commit/227e21c5a2ef32455fca8820d7a5696041bd4cdb))
* **specs:** revise records 0025 and 0026 after the step 6 review ([32b12d8](https://github.com/nicsuzor/academicOps/commit/32b12d8d9f7d877a7d8732ba932920836022c0ca))
* unattended sessions are checked at task boundaries, not traced ([#3993](https://github.com/nicsuzor/academicOps/issues/3993)) ([484421a](https://github.com/nicsuzor/academicOps/commit/484421ad1f52dda81e4f2ab0ffa4e4e2a44ddca0))

## [2.1.0](https://github.com/nicsuzor/academicOps/compare/v2.0.0...v2.1.0) (2026-12-27)

### Features

- **axioms:** remove fail-fast and apply approved failure-rule simplifications (ADR 0022) ([fd6a1ec](https://github.com/nicsuzor/academicOps/commit/fd6a1ec58abb1664012353323408bf161d783569))
- **build,specs:** prepend receiver brief check in built agy crew agents (ADR 0011) ([5aefdc4](https://github.com/nicsuzor/academicOps/commit/5aefdc43b6cb582a4cf6e02393697d68aafb019a))
- **crew:** build ADR 0011 Claude receiver-check injection and autoMode tier cleanup ([da79a52](https://github.com/nicsuzor/academicOps/commit/da79a52e56714ef949836f028f7cb9be319e5890))
- **crew:** compose only the steps workflows require, onto placed tasks ([d3d2507](https://github.com/nicsuzor/academicOps/commit/d3d2507281deee7bd816a5f0edb91a060c9cf2f6))
- **crew:** compose recurring coordinator jobs once ([bc52ae0](https://github.com/nicsuzor/academicOps/commit/bc52ae08451239b4ce2a9adc574f419b5a1cc29a))
- **crew:** make placement the sole creator of tasks ([1db3de7](https://github.com/nicsuzor/academicOps/commit/1db3de77248da2c79d35a7433ddf78238198be52))
- **crew:** prepend ADR 0011 receiver check in built Claude crew agents ([0ede85f](https://github.com/nicsuzor/academicOps/commit/0ede85f00c2ce38977f02a333327b1a0434b51c4))
- **crew:** report decomposed nodes as needing composition ([b12886e](https://github.com/nicsuzor/academicOps/commit/b12886eb849e5481f7e212018bc62a9a1f58ca2d))
- **crew:** report placed tasks as needing composition before dispatch ([80b7a24](https://github.com/nicsuzor/academicOps/commit/80b7a24e2cb3b8d89d6d5759687e11d46b907cfd))
- **crew:** state the composer's role, brief use and direct paths ([6cb7010](https://github.com/nicsuzor/academicOps/commit/6cb701075836bbb646ca509a7fd39bda459d0c75))
- **ida,crew,build:** ship ida on agy and fix crew orchestration ([56fdbb6](https://github.com/nicsuzor/academicOps/commit/56fdbb698e220a93f0ec57627d202e56042ad0cb))
- **ida,crew,build:** ship ida on agy and fix crew orchestration ([c1c0e19](https://github.com/nicsuzor/academicOps/commit/c1c0e1917b0bfdd8db180e241c2e8bf953752d8f))
- **ida,crew,tools,specs:** build passed ADR 0017 Phase 2 Changes 8-10, ADR 0019, and ADR 0020 ([4f32e8a](https://github.com/nicsuzor/academicOps/commit/4f32e8ae9b969792fe64c3627ad720e4a78c6a85))
- **ida,specs:** build ADR 0017 Change 3 for in-session subagent reply completion before twin exit ([553fb81](https://github.com/nicsuzor/academicOps/commit/553fb817c367c2148ad808eb2fc410c0aea7bf6e))
- **ida,specs:** build ADR 0017 Changes 1, 2, and 4 for twin concurrency and actionable short summaries ([dd0284e](https://github.com/nicsuzor/academicOps/commit/dd0284eb9b8a8cdb263f12734bfe46a688046672))
- **ida,specs:** build ADR 0017 Phase 2 Change 11 verbatim review verdict carve-out and sync Phase 2 status ([a4669eb](https://github.com/nicsuzor/academicOps/commit/a4669eb825001924cd217e042f6fc6058c2dec01))
- **ida:** add /nope skill, Claude Duet fold, and rewrite/ida.md clean-up ([c71d0af](https://github.com/nicsuzor/academicOps/commit/c71d0af7d74208f1d67104b4f847b6076640c0b2))
- **ida:** build ADR 0013 parallel topic-grouped delegation fan-out ([9f5e7cb](https://github.com/nicsuzor/academicOps/commit/9f5e7cbb3c0f1ce976ff2c932e8dd2f35d09de48))
- **ida:** build ADR 0017 two-Ida receipt-checking chain ([7d40d1f](https://github.com/nicsuzor/academicOps/commit/7d40d1ffdb6a1a715fdd33c5f9f17f770acf318e))
- **ida:** list a reply's sources below the fold (ADR 0021) ([d80cde6](https://github.com/nicsuzor/academicOps/commit/d80cde6b2b66af3a7287c36237c632a2d087ea29))
- **ida:** narrow Ida Agent tool allowlist to 6 plugin targets (ADR 0012) ([790ba55](https://github.com/nicsuzor/academicOps/commit/790ba556bfea3a54819bd43c64edc6951f886258))
- **ida:** set out placement, composition and briefing for the twin ([e7e3161](https://github.com/nicsuzor/academicOps/commit/e7e3161e3530065b2aa426211bc924b6c132b68d))
- **test:** add fail-closed loopback isolated test-KB harness for destructive live tests ([c793b9f](https://github.com/nicsuzor/academicOps/commit/c793b9f6bcb6862f250ecdad131d8f0b8f931477))
- **workflows:** add delegate, carry-out and deliver; stakes-based review trigger ([df6235c](https://github.com/nicsuzor/academicOps/commit/df6235c84f4fd7b69f36c2ab1cd81e885de3d3b6))

### Bug Fixes

- **agents:** require count-first confirmation on uncounted bulk deletions ([e679f46](https://github.com/nicsuzor/academicOps/commit/e679f46c19328fc1c68d1833dfb6ff2c0ebb7d08))
- **build:** fail the build when a rule lacks valid frontmatter ([465e71b](https://github.com/nicsuzor/academicOps/commit/465e71bc42e433b89bc36cbe41d71b021bd74383))
- **crew,ida,specs:** add bayard own-skill bindings, expose wf-reconcile criteria check in description, and tighten twin verbatim/clean-before-acting receipt gate ([ac44b22](https://github.com/nicsuzor/academicOps/commit/ac44b2291aed634218a27720a625d09dae5c2833))
- **crew,ida,specs:** settle axiom-answered questions before escalating and align checker-down to halt-on-failure ([0a7b8b5](https://github.com/nicsuzor/academicOps/commit/0a7b8b5d88ee982e48a3217e0920c38ab9c57eda))
- **crew,ida:** cover prescribed method in do-one-thing brief check and split ida.md routing from briefing ([a35276c](https://github.com/nicsuzor/academicOps/commit/a35276c55f510de26880974022ed10b502c1bd1d))
- **crew,ida:** remove remaining in-session repo-edit restrictions ([00259a4](https://github.com/nicsuzor/academicOps/commit/00259a4da33843d738564c89ec77e89312d165c6))
- **crew,specs:** align equivalent-tool failure handling, observable twin routing, worker model/shell permissions, and skill contracts ([f6a1eaa](https://github.com/nicsuzor/academicOps/commit/f6a1eaaded1eb354aba907eba1ccfd3d1537782e))
- **crew,specs:** align evidence-contract, wf-reconcile, and decompose to landed brief-visible routing ([#3974](https://github.com/nicsuzor/academicOps/issues/3974)) ([6f1a852](https://github.com/nicsuzor/academicOps/commit/6f1a852fc37c4860cd8e2591ff969e7383fa8e9a))
- **crew,specs:** remove run_command from headless-bare and align worker as non-shell (ADR 0018) ([178b3c2](https://github.com/nicsuzor/academicOps/commit/178b3c294149ad17c05ae29f982d7f0851686dd1))
- **crew,tools:** align isolated review wording and workflow template review trigger ([427d948](https://github.com/nicsuzor/academicOps/commit/427d9483aff1f104863fd710203ae0fbffeda93d))
- **crew:** a receiving agent sends back a brief that is unfaithful to its ask or breaks the axioms ([44cc0b0](https://github.com/nicsuzor/academicOps/commit/44cc0b07ace8790e97f6e4146d55aea4d1e2ad5b))
- **crew:** align pull direct-execution exemption with reify and ADR 0016 ([d4227f5](https://github.com/nicsuzor/academicOps/commit/d4227f5c8eed2d5d18a5b8c7a861d972bbc73445))
- **crew:** bound pauli/james lookups to ask scope and batch multi-record reads ([a9e8a7f](https://github.com/nicsuzor/academicOps/commit/a9e8a7f172c8e6123161693c5f01a68ed41ae8d7))
- **crew:** carry settled goal and criteria as written in pauli ([7452ee6](https://github.com/nicsuzor/academicOps/commit/7452ee6af15b5b759da4aae553fb88a157e91f73))
- **crew:** compose an intact ask whatever the caller adds beside it ([87c116b](https://github.com/nicsuzor/academicOps/commit/87c116b36e1c9a2dad9a88ccc646983b61905705))
- **crew:** describe placement's sections without a prohibition ([f3ceba1](https://github.com/nicsuzor/academicOps/commit/f3ceba10bdc43e68128009ed666521b9830e4999))
- **crew:** drop the in-session repo-change prohibition from the coordinator ([17b8611](https://github.com/nicsuzor/academicOps/commit/17b86114a5a1bf9b2d274c623d5e672d042dd5ab))
- **crew:** fold the brief check into do-one-thing's authority clause, as both step 7 reviews asked ([26d23d9](https://github.com/nicsuzor/academicOps/commit/26d23d98e8d8446173d9bf6aa413c9ae3f74cdf5))
- **crew:** keep bot GitHub token out of CLAUDE_ENV_FILE ([#3861](https://github.com/nicsuzor/academicOps/issues/3861)) ([4d712b0](https://github.com/nicsuzor/academicOps/commit/4d712b074c7a50e4e56ad49346d69740415749a6))
- **crew:** keep dump handovers concise and cite durable bulky evidence ([835c045](https://github.com/nicsuzor/academicOps/commit/835c0453545c72662b0fc1f4a1afcda93225960f))
- **crew:** keep pauli on default scope and report what searches left out ([577312f](https://github.com/nicsuzor/academicOps/commit/577312f0d6baea7d26e3ff0b3ac59d8797d6ba22))
- **crew:** make pauli's no-widening limit govern every search, not only an empty one ([019ede8](https://github.com/nicsuzor/academicOps/commit/019ede8b57a3be606d4d41ba692bf9537efc19e8))
- **crew:** name no particular review workflow, state the micromanaging rule outright, and record both in the decision records ([b1e2f50](https://github.com/nicsuzor/academicOps/commit/b1e2f50c16c0cb757e269bdf5cea735fd216f6e9))
- **crew:** name settled goal and criteria generically in composition ([d5f5e07](https://github.com/nicsuzor/academicOps/commit/d5f5e07dbc7a49462ea42ea06871afe7126ddafb))
- **crew:** pass issue body directly when creating issues ([79ea1cb](https://github.com/nicsuzor/academicOps/commit/79ea1cb69f5d40bbd4fb1bbe9df492e47d9d524c))
- **crew:** remove axiom clauses encouraging guards and cross-references ([c3b089e](https://github.com/nicsuzor/academicOps/commit/c3b089efb89cd99a89f769ae45049e00eff1c986))
- **crew:** remove inside-Ida restrictions on spawning workers and reviewers ([5bc34d5](https://github.com/nicsuzor/academicOps/commit/5bc34d5d0f2254a8b7ad0637118d7b201551a33e))
- **crew:** restore pauli stop-on-empty search limit while keeping default scope first ([042800e](https://github.com/nicsuzor/academicOps/commit/042800e8d7e78d6f2ac9e10a620fd0c53a4d6a9c))
- **crew:** restore proportionate and single-source-of-truth axioms to dev ([4bc9b60](https://github.com/nicsuzor/academicOps/commit/4bc9b60f4c51d7cd3d09192167ae1d8f3e580eb2))
- **crew:** route james's peer hand-offs by what the brief says ([a6a0b0d](https://github.com/nicsuzor/academicOps/commit/a6a0b0d4ab365d1b52883f8043a6334be3cca364))
- **crew:** route pull's peer hand-offs by what the brief says ([a1d4247](https://github.com/nicsuzor/academicOps/commit/a1d4247ac818a796a173d497e369335ca6adc96e))
- **crew:** separate a dropped limit from split work in the brief check, and tie send-back to halt-and-report ([b0b4ffc](https://github.com/nicsuzor/academicOps/commit/b0b4ffca1765856fedb7e1dd42adfa21a41fe8fa))
- **crew:** state composition rules as what the composer does ([61b4f7f](https://github.com/nicsuzor/academicOps/commit/61b4f7f1e35ad1b6ff7a4352d9721f91af8e058b))
- **crew:** state each placement fact once, in /q, and stop requiring a verbatim Ask ([5b45b12](https://github.com/nicsuzor/academicOps/commit/5b45b12fd4b2b2443b6edb027fec7e03a9957d2d))
- **crew:** state intake's sections and composition report as actions ([d51c38a](https://github.com/nicsuzor/academicOps/commit/d51c38a798c40f2c53fbf636e1e3cf701b04ad47))
- **crew:** state settled goal and criteria generically in task intake ([f4deb07](https://github.com/nicsuzor/academicOps/commit/f4deb07b391dd0e3351aad32d681a6b29e8592fd))
- **crew:** state the composer's role and direct paths as actions ([91176d9](https://github.com/nicsuzor/academicOps/commit/91176d9410f74bba6432d15270d45ed4d0704ff8))
- **crew:** state the coordinator line as what the coordinator does ([adfd12f](https://github.com/nicsuzor/academicOps/commit/adfd12f375d40cb70aa11615ff639d121152f6b2))
- **crew:** state the review procedure once, drop a review edit mode nothing grants, and keep the in-session boundary with its executors ([e892027](https://github.com/nicsuzor/academicOps/commit/e8920270615c4402faaa43b17a79a4509e0240cf))
- **crew:** stop injecting a caller_session line into agy sessions ([f3fb43c](https://github.com/nicsuzor/academicOps/commit/f3fb43cea7cbed44f3862f47f4bd0567239065d2))
- **crew:** templates that need a qualitative judgment say to assemble a proportionate review and carry no method of their own ([cafb3a2](https://github.com/nicsuzor/academicOps/commit/cafb3a2963cd2d3de0f5d995ba09fb23eb213940))
- **crew:** treat settled goal and criteria as part of bayard's ask ([5bbe809](https://github.com/nicsuzor/academicOps/commit/5bbe80959af5b4d94f4bb92864c7b4c0382a1fa5))
- **hearsay:** name the check handle the framework actually issues as the receipt ([fe44f21](https://github.com/nicsuzor/academicOps/commit/fe44f21ef5745bded7f8e76dc9f0aa54dcb04d23))
- **hooks:** preserve subagent and parallel tool span durations ([520efb8](https://github.com/nicsuzor/academicOps/commit/520efb87f3418e21c98ed731bb58db87d84eb7c5))
- **hooks:** remove Cowork skip from hook dispatcher ([75cd8b3](https://github.com/nicsuzor/academicOps/commit/75cd8b32ae17ffa7dbcf5f1d102467d54942f1f8))
- **ida-telegram:** align send_rich_message claim check to claims-only contract ([25819dc](https://github.com/nicsuzor/academicOps/commit/25819dc132969e7a5047dc9cc40a45c865598791))
- **ida,crew,ida-telegram:** remove hearsay-check exclusions from other agents' instructions ([533a2a8](https://github.com/nicsuzor/academicOps/commit/533a2a8d86490fda555ab30510269922211cdd95))
- **ida,crew,specs:** close four rc.26 conformance defects in downward check, Bayard routing, verbatim receipt checks, and non-fold CLI layout ([dfd0604](https://github.com/nicsuzor/academicOps/commit/dfd06040405e2b07f81e4598ea1499e99d71daf6))
- **ida,crew,tools,specs:** close short-path post-rc.28 conformance clarifications ([8eb0c33](https://github.com/nicsuzor/academicOps/commit/8eb0c332c8c3581c92f02820ec34711f98e696ef))
- **ida,crew:** answer step 10 REVISE on 5e6333bd (pauli.md, ADR 0011, ida.md) ([baf2796](https://github.com/nicsuzor/academicOps/commit/baf2796261fc815d9517341f085fae2a9643b1c7))
- **ida,crew:** fix twin hand-off recursion, async waiting, summary verify_claims, and empty-search send-backs ([5e6333b](https://github.com/nicsuzor/academicOps/commit/5e6333bdb61aa1ec203a3e92d150659ddaf39f6e))
- **ida,specs:** apply two-Ida checking chain, downward verify_claims, checker actions, short summaries, and rc.24 fixes ([8de7ea3](https://github.com/nicsuzor/academicOps/commit/8de7ea3ab9e1064cd63b52be16ce61e4f74f2b06))
- **ida:** add scheduling, task, coordination, and hearsay allowlist support ([d207722](https://github.com/nicsuzor/academicOps/commit/d2077225b1f01d5c8f6396b2f9a38d1c813b9927)), closes [#3967](https://github.com/nicsuzor/academicOps/issues/3967)
- **ida:** align unknown-handle recovery, post-check handle carve-out, and rewrite skill decoupling ([825b21a](https://github.com/nicsuzor/academicOps/commit/825b21a98bb4f564e29104a75eef48c38bbe709f))
- **ida:** check final laid-out replies verbatim, harden reload, waiting, and expired-handle recovery ([8d7b011](https://github.com/nicsuzor/academicOps/commit/8d7b01123b19fe38f2409a0e3eb6cdcac6631fa6))
- **ida:** crew briefs carry no method of Ida's own; workflow questions go to bayard first ([22965ea](https://github.com/nicsuzor/academicOps/commit/22965eabecea80b08c9fe35b4110f76e0d1c5c5a))
- **ida:** deliver unchecked warning when claim check can't run and fix /nope review defects ([3a49007](https://github.com/nicsuzor/academicOps/commit/3a49007ecb94f63cf23dc6ba05c0e806c1029b61))
- **ida:** drop exclusion from the plugin description ([9be2065](https://github.com/nicsuzor/academicOps/commit/9be2065a37b1fb179ff3d671185a06c5cc6e8007))
- **ida:** end the turn that only started the twin with no text ([be9f94c](https://github.com/nicsuzor/academicOps/commit/be9f94c6f477476e9047a07635c8792726eb3ba4))
- **ida:** frame downward congruence checks as explicit arguments and tighten role routing ([ec0b3e5](https://github.com/nicsuzor/academicOps/commit/ec0b3e51804e3881036aa579e94ebbe18242b88c))
- **ida:** hand-offs carry the user's words, not Ida's reading of rules or method ([19ebf43](https://github.com/nicsuzor/academicOps/commit/19ebf432249cab44dbb6680c51dfa9cb962a427b))
- **ida:** keep the twin's composition briefing to what it sends ([a6db92a](https://github.com/nicsuzor/academicOps/commit/a6db92a406f58aa26cb9730d7cb51801ad908e91))
- **ida:** keep verified replies unedited, align rewrite actor attribution, and tighten format limits and reload ([fdbcafa](https://github.com/nicsuzor/academicOps/commit/fdbcafad4134bef83004d5c29c6bb1fefdfd1ec2))
- **ida:** make waits silent, attribution exact, and relay literal ([f32ba32](https://github.com/nicsuzor/academicOps/commit/f32ba3203cc667161b936a22cea9726b048e5c86))
- **ida:** narrow no-subagent-to-subagent rule to peer crew hand-offs ([6abbedf](https://github.com/nicsuzor/academicOps/commit/6abbedfdaada5c6b05b5c9fc8721586bc46239a0))
- **ida:** pass run_in_background false explicitly and require loading ida:rewrite on every reply ([321db6e](https://github.com/nicsuzor/academicOps/commit/321db6eda90e4b426939da0c2d78b7258c67733a))
- **ida:** remove pkb_search and pkb_locate tool grants per ADR 0012 ([6fb9943](https://github.com/nicsuzor/academicOps/commit/6fb994386d4434116b3bc738ffdfe23ef4538df5))
- **ida:** remove remaining PKB discovery and listing tool grants per ADR 0012 amendment ([b560f3e](https://github.com/nicsuzor/academicOps/commit/b560f3ee18e2b27a446e470ef66f46e4d1840444))
- **ida:** remove unrequested Task* and ListAgents grants from ida.md ([6ed07b2](https://github.com/nicsuzor/academicOps/commit/6ed07b228dfbf7dc7d77436a1182fb77a8897f06))
- **ida:** replace standalone prohibition heading with positive briefing lead ([36ebad5](https://github.com/nicsuzor/academicOps/commit/36ebad59bafd577de15dfef178a6c857aef14088))
- **ida:** require tool-loaded rewrite skill on every turn ([9b6d54a](https://github.com/nicsuzor/academicOps/commit/9b6d54a9d8a46621adee8502d12f0b88c272ad62))
- **ida:** restore ida.md routing sentence to match ADR 0011 verbatim ([9604b1c](https://github.com/nicsuzor/academicOps/commit/9604b1cc3bc3758f2f828c15c86befee7cde4559))
- **ida:** restore TaskCreate, TaskGet, TaskList, and TaskUpdate tools ([56ba4dd](https://github.com/nicsuzor/academicOps/commit/56ba4dd71f2006117e702d2772164dcaa732cc6a)), closes [#3967](https://github.com/nicsuzor/academicOps/issues/3967)
- **ida:** restore the clean-check rule and the full obvious-error action ([c0a9e27](https://github.com/nicsuzor/academicOps/commit/c0a9e27aecc0137d6a22770140629a7f3905029a))
- **ida:** say the twin's knowledge-base tools read named records, not search for answers ([943096f](https://github.com/nicsuzor/academicOps/commit/943096fcc769f666a7ebaffbd955a645ae705583))
- **ida:** send every repository change to a tracked worker, as james requires ([4e22776](https://github.com/nicsuzor/academicOps/commit/4e227767e5b65963f5c575066e2fc35d866ade87))
- **ida:** send independent asks to parallel subagents grouped by topic ([59adf22](https://github.com/nicsuzor/academicOps/commit/59adf22dfc8ec95012ef289569ed9d5bd2d7f1d7))
- **ida:** send the twin's read-only lookups through the crew, as its delegation rule says ([4ca8f85](https://github.com/nicsuzor/academicOps/commit/4ca8f8519abc934cf08a93f9fdda04347e57fde1))
- **ida:** state the twin's checks and peer routing as directions ([b88fdd8](https://github.com/nicsuzor/academicOps/commit/b88fdd8920d2974d1426245155e171d744372216))
- **ida:** stop async twin polling, align hearsay handle scope, and stop twin re-verification ([a17a64c](https://github.com/nicsuzor/academicOps/commit/a17a64c0d3e549529c4f01b821d46daab1abc5bc))
- **ida:** tighten summary faithfulness, user format limits, no-disclaimer relay, and gap narrowing ([fe8fb5b](https://github.com/nicsuzor/academicOps/commit/fe8fb5b8debe3ac3e468484e5133091aed8bd310))
- **instructions,specs:** address Step 10 precision notes on ADR 0015 pass ([f1905b1](https://github.com/nicsuzor/academicOps/commit/f1905b16905979be2daec5beb1ce77a54782280a))
- **instructions:** build Step 6-passed 2026-12-26 conformance amendments ([5b0ae4f](https://github.com/nicsuzor/academicOps/commit/5b0ae4f7c2e337d623adcfa018e745a5460d8392))
- **instructions:** build Step 6-passed follow-up amendments to ADRs 0017 and 0019 ([462370a](https://github.com/nicsuzor/academicOps/commit/462370ae3ca478b8f6ab4fe3968e2d8f902b97b6))
- **instructions:** close Step 10 REVISE on ida.md async wait and ADR line refs ([8b16e7d](https://github.com/nicsuzor/academicOps/commit/8b16e7d187947cc2e79da1af8f6a28c24415c845))
- **q:** keep a written Ask unchanged by later composers and workers; directed audit still follows the change steps ([ef4e141](https://github.com/nicsuzor/academicOps/commit/ef4e141bba370a57090d43ce99bcf18c85cfcd2c))
- **reify:** include a workflow only where its own "When to include" applies ([6380c69](https://github.com/nicsuzor/academicOps/commit/6380c69b8f6787f7e4231d2287018c7b1b542597))
- **specs,tools,ida:** resolve isolated review findings on ADR 0010, craft ceilings, model codenames, and manifests ([097814b](https://github.com/nicsuzor/academicOps/commit/097814b50397308987ad83a04fa56fd0268a2374))
- **specs:** replace private claim-checker repository references with functional wording ([cceda45](https://github.com/nicsuzor/academicOps/commit/cceda45085093a95771ddd733ee3b6d144614d2b))
- **specs:** use full repo-relative paths in startup-core-routing.md ([ce09983](https://github.com/nicsuzor/academicOps/commit/ce09983b701947736f5f1aad167f065e9a43d566))
- **tools:** name required code parameter for portal tools in phoenix skill ([8e26d32](https://github.com/nicsuzor/academicOps/commit/8e26d32836f826c7ec3701d544b528ad626b01f1))
- **tools:** restore author anti-patterns in style skill ([a732afd](https://github.com/nicsuzor/academicOps/commit/a732afde79ac271026aec3d1423a40a2e7fa2237))
- **wf-reconcile:** checking finished work against its criteria is reconciliation ([34831be](https://github.com/nicsuzor/academicOps/commit/34831be2a81af0cbb9649a9cc0a0ab8bdb37da5a))

### Reverts

- **crew:** restore pre-d2077225b auto-mode.json allowlist entry ([0be75e7](https://github.com/nicsuzor/academicOps/commit/0be75e7ac82bfd3051525a0d56fd9196ae52e305))

### Code Refactoring

- **crew,ida,tools,specs:** address isolated review findings on CORE.md, AGENTS.md, SURFACE-INIT.md, and peer-traffic wording ([8a143e8](https://github.com/nicsuzor/academicOps/commit/8a143e873a72ce36087db1ea452d30bfe0e26783))
- **crew:** align skills and workflow seeds to positive function-based instructions ([7a32440](https://github.com/nicsuzor/academicOps/commit/7a324409631cad70097dae24debb09dc9f72ddd3))
- **crew:** fold the qualitative-review skill into the review workflow and bar briefs from adding to the ask ([c36b2cc](https://github.com/nicsuzor/academicOps/commit/c36b2cc86396667786428a86e8811f3cbe051128))
- **crew:** rewrite prohibitions positively and decouple cross-plugin refs in core and agents ([cdb1695](https://github.com/nicsuzor/academicOps/commit/cdb1695df7255d02a75e4eb75ec853e0cf27cff9))
- **ida,ida-telegram:** align prohibitions, rewrite tool grant, and cross-plugin refs ([f258e11](https://github.com/nicsuzor/academicOps/commit/f258e110a0ec4e0e01876546f6d3dae0632e6a1e))
- **instructions,specs:** apply ADR 0015 reference-by-function pass ([4d2d165](https://github.com/nicsuzor/academicOps/commit/4d2d165878c0bd643a6d973f5220dc78c80206e1))
- **tools:** rewrite prohibitions positively, restore immutable-data notice, and fix defects ([8ccd0e3](https://github.com/nicsuzor/academicOps/commit/8ccd0e330a297b84242ea615e17cbb80549e5328))

### Documentation

- **adr-0018:** drop the crew:worker live re-run from release verification ([3c0c0fd](https://github.com/nicsuzor/academicOps/commit/3c0c0fdb1f83ea3ac006e540bd269ef6fe01e426))
- **adr:** close remaining 3 wording defects in ADRs 0009 and 0017 ([b5d2c50](https://github.com/nicsuzor/academicOps/commit/b5d2c5040c1e6bf0d5e9c0d7afa82dd8ee25fdcb))
- **adr:** propose 2026-12-26 follow-up amendments to ADRs 0017 and 0019 (unbuilt) ([421e448](https://github.com/nicsuzor/academicOps/commit/421e44812438da649bfcd807deea7ba7f0f1104f))
- **adr:** propose ADR 0022 for isolated test KB and count-first bulk-delete confirmation ([aa77a98](https://github.com/nicsuzor/academicOps/commit/aa77a986a24345e156c05f07c6ac1084b15e213e))
- **adr:** propose ADR 0022 removing fail-fast axiom and simplifying failure rules ([946cd36](https://github.com/nicsuzor/academicOps/commit/946cd36eda3188b2ba7d3eecd5c77d5fdba1aff0))
- **adr:** resolve all four Step 6 REVISE defects and non-blocking notes on ADR 0022 ([d765522](https://github.com/nicsuzor/academicOps/commit/d7655221ff5123dc0cef98d4919e6b28a9c2e811))
- **adr:** resolve final Step 6 REVISE on ADRs 0009 and 0017 ([80ffad6](https://github.com/nicsuzor/academicOps/commit/80ffad615b7b5ef9dd338b646b3a8951c36137e9))
- **adr:** resolve Step 6 REVISE on ADR 0019 handlers.py branch order and formatting ([bf9a288](https://github.com/nicsuzor/academicOps/commit/bf9a288e9898e1967c7858204e3dd64f5d864dfc))
- **adr:** resolve Step 6 REVISE on ADRs 0007, 0009, and 0017 ([d3a15e6](https://github.com/nicsuzor/academicOps/commit/d3a15e6b843cf4d9b2058823f7eae9d5509c67fc))
- **adr:** revise proposed 2026-12-26 amendments per Step 6 review ([550d1d7](https://github.com/nicsuzor/academicOps/commit/550d1d7cae9417cb2742f70fd6b7fceb4bc3541b))
- **adr:** revise proposed ADR 0022 to answer both pre-build reviews ([8427093](https://github.com/nicsuzor/academicOps/commit/842709312df2835fe27f29c3e38f6dd1d4a2c83d))
- **adr:** revise proposed ADR 0022 to owner-approved wording ([5d77eaa](https://github.com/nicsuzor/academicOps/commit/5d77eaafdf941e3698e4c9df74439018b4b3cb7e))
- connect entry points and fix stale plugin and claim-check descriptions ([4146194](https://github.com/nicsuzor/academicOps/commit/4146194e8595b9c12c728218524c74de10a0829a))
- correct statements that are false against the code and the other specs ([e879224](https://github.com/nicsuzor/academicOps/commit/e8792244d32e983c30cab5919f6119894c039fae))
- **crew:** describe peer routing without naming the ida plugin ([c420d31](https://github.com/nicsuzor/academicOps/commit/c420d311e6d905ab5f0f6cb48d231db53a895fbb))
- **crew:** remove unused agy sandbox spec and scope auto-mode.json to Claude Code ([475d7ef](https://github.com/nicsuzor/academicOps/commit/475d7ef6011cac1f2114f3ffe8006423ece7d2fd))
- **crew:** sync universal workflow seeds with live workflow store and observable twin routing ([8abf7de](https://github.com/nicsuzor/academicOps/commit/8abf7de7a691fabb8550901a6560017412201ba9))
- **decisions,crew,specs:** propose ADR 0018 for crew:worker command(*) permission and revert unreviewed edit ([8108f0e](https://github.com/nicsuzor/academicOps/commit/8108f0e58963a5c4423cc5893131572f4c29c72e))
- **decisions,specs:** amend ADR 0015 and align specs with instruction conformance ([590fd9a](https://github.com/nicsuzor/academicOps/commit/590fd9a712ba3296dc0e5d9a8a1f00913ef1ed20))
- **decisions,specs:** propose ADR 0011 build-time receiver-check prepend for agy crew agents ([f247f38](https://github.com/nicsuzor/academicOps/commit/f247f3841385c3256cedfb82feaa8ae153d712e1))
- **decisions,specs:** record v2.0.1-rc.26 Ida and Bayard conformance refinements in ADRs 0016 and 0017 ([6fca935](https://github.com/nicsuzor/academicOps/commit/6fca9351f3c56ce22c89d13a91cc3145f837e000))
- **decisions,specs:** revise ADR 0017 Change 3 to close Step 6 Defects 3.1-3.3 ([f495010](https://github.com/nicsuzor/academicOps/commit/f495010e116b1f8705d5e605116e8554a1f7db1c))
- **decisions,specs:** revise ADR 0017 for twin concurrency, worker completion, and short-summary alignment ([23ff8fb](https://github.com/nicsuzor/academicOps/commit/23ff8fb6f779aadef9a446c926f758f5a24ead4e))
- **decisions,specs:** revise ADR 0018 with live sandbox probe results and Option 2 decision ([070ecd3](https://github.com/nicsuzor/academicOps/commit/070ecd35c8901cd0c6886106e652e560e8dd9861))
- **decisions:** accept ADR 0011 after its reviews passed and the live re-run on the revised wording ([a86781d](https://github.com/nicsuzor/academicOps/commit/a86781d25218070011758b02fe489ee73dc985c5))
- **decisions:** add ADR 0017 for two-Ida receipt checking chain ([d6b8a19](https://github.com/nicsuzor/academicOps/commit/d6b8a193509f501ccb4aea87a06806e987eb7aed))
- **decisions:** align ADR 0005 in place with axioms-ownership spec ([9195565](https://github.com/nicsuzor/academicOps/commit/9195565a5286a4cc575b634dc9b429f63714fdfc))
- **decisions:** align ADR 0007 line 33 with single-store type: workflow state ([3205e48](https://github.com/nicsuzor/academicOps/commit/3205e48da736d730833c53b55bfb9b0825696ba7))
- **decisions:** align ADR 0010, specs index, and evidence contract with implemented Telegram adapter ([fb2691d](https://github.com/nicsuzor/academicOps/commit/fb2691dc152f7770217e659346647eb75e2cb069))
- **decisions:** align ADR 0017 with ADR 0012 on removing Reading 2 ([5246282](https://github.com/nicsuzor/academicOps/commit/5246282fc9b399464a4e50e390ee18bfd999521d))
- **decisions:** amend ADR 0011 to adopt Claude build-time receiver-check injection and auto-mode cleanup ([4dc0d40](https://github.com/nicsuzor/academicOps/commit/4dc0d402ba569a8a2c9ada00e202f1642827cab2))
- **decisions:** amend ADR 0011 to cover prescribed method and split ida.md routing from briefing ([7637de3](https://github.com/nicsuzor/academicOps/commit/7637de340b7feaddbd920b2a2877fa28dd4d7859))
- **decisions:** answer REVISE verdicts on ADR 0011 rc.20 notes ([0c4118d](https://github.com/nicsuzor/academicOps/commit/0c4118d6b85f21c64e4deca7995b70ce4c06527d))
- **decisions:** answer Step 6 REVISE verdict on ADR 0014 ([#3972](https://github.com/nicsuzor/academicOps/issues/3972)) ([29f7e11](https://github.com/nicsuzor/academicOps/commit/29f7e11ed9aff2dfc1e256244f5e4f227d4f1c85))
- **decisions:** answer the ADR 0010 re-review's two blocking points ([477fc9f](https://github.com/nicsuzor/academicOps/commit/477fc9f6be481d8cad71f034fe6ecd08771da7c1))
- **decisions:** bring ADR 0017 instruction statements in line with directions ([f3e2ccb](https://github.com/nicsuzor/academicOps/commit/f3e2ccbb904c3095977ec15cb709984c935d83ed))
- **decisions:** close ADR 0012 Step 6 blocking findings ([626dcb1](https://github.com/nicsuzor/academicOps/commit/626dcb1597da0d0dac40b11e76b991564feb06b9))
- **decisions:** hold ADR 0010's edit_message check until the checker-down ruling ([7a97652](https://github.com/nicsuzor/academicOps/commit/7a97652cc0112ea83bfc77707af18b088ed99286))
- **decisions:** name the ida agent file that exists in ADR 0007 ([85e44e4](https://github.com/nicsuzor/academicOps/commit/85e44e4b415ceb183f84a06bd2a5d91cbda8c79a))
- **decisions:** propose 2026-12-26 main-instruction conformance amendments pending Step 6 review ([89879c6](https://github.com/nicsuzor/academicOps/commit/89879c6df004ba9e77bb1a4c3c5e7810d03d9ba4))
- **decisions:** propose ADR 0011 amendment for p5 receiver check and scoring ([200701f](https://github.com/nicsuzor/academicOps/commit/200701f09abc1144795c7d48ed64044a14158be1))
- **decisions:** propose ADR 0012 amendment for remaining discovery grants and record rc.19 ADR 0011 results ([06224b6](https://github.com/nicsuzor/academicOps/commit/06224b662cea6ec28498797445bfe257070edc28))
- **decisions:** propose ADR 0012 amendment to restrict Ida Agent targets ([4bca536](https://github.com/nicsuzor/academicOps/commit/4bca536665314d26ac99ac8a83d980c5126dd679))
- **decisions:** propose ADR 0012 removing pkb_search and pkb_locate grants from ida.md ([8b3d1e2](https://github.com/nicsuzor/academicOps/commit/8b3d1e24c951521ad55e2a01255d538bd3f5fb12))
- **decisions:** propose ADR 0013 for parallel topic-grouped fan-out in ida.md ([aa91320](https://github.com/nicsuzor/academicOps/commit/aa913205c82a1651d800c29126e4e252f350a6d5))
- **decisions:** propose ADR 0014 for equivalent tool choice ([#3972](https://github.com/nicsuzor/academicOps/issues/3972)) ([85857f7](https://github.com/nicsuzor/academicOps/commit/85857f7275f91827ba094851ce534ce3e1342ede))
- **decisions:** propose ADR 0015 for reference-by-function instruction pass ([988e7ca](https://github.com/nicsuzor/academicOps/commit/988e7ca758f60d721794389ba68ba5fb5ebdbb7e))
- **decisions:** propose ADR 0017 Phase 2, ADR 0019, and ADR 0020 pending Step 6 review ([9074a53](https://github.com/nicsuzor/academicOps/commit/9074a530cd8538e0fc08a10e604f8b0d4189505e))
- **decisions:** propose ADR 0021 for Ida citations below the fold pending Step 6 review ([121ae48](https://github.com/nicsuzor/academicOps/commit/121ae48f3b132d39657020d5849e9f2af232a551))
- **decisions:** record ADR 0010's step 6 PASS and apply its wording notes ([55b5cf1](https://github.com/nicsuzor/academicOps/commit/55b5cf13d41e8489ef287a6ea31d4c707aee30dd))
- **decisions:** record rc.20 Face-side skipped rewrite and check on ADR 0011; no plugin fix, no new tag ([b53cc86](https://github.com/nicsuzor/academicOps/commit/b53cc86ab437deff59f2e5433b2a48a467ca1f59))
- **decisions:** record rc.20 live re-test results on ADR 0011; no plugin fix, no new tag ([d01cea7](https://github.com/nicsuzor/academicOps/commit/d01cea7ca51e5e35cec3702a10c1a4d3d78df49c))
- **decisions:** record removal of ADR 0017 Reading 2 and align specs ([e21a784](https://github.com/nicsuzor/academicOps/commit/e21a784a68a28adc2d1cc83bd75688924efc2352))
- **decisions:** record the brief check on receipt, and fix what the PR review found ([120276b](https://github.com/nicsuzor/academicOps/commit/120276be70919f72c4b8aa6a0d2fd9bafb33a127))
- **decisions:** record the re-review of the narrowed ADR 0010 (REVISE) ([1c296ed](https://github.com/nicsuzor/academicOps/commit/1c296edc4952cd004651daaee73acdc890d5d8a1))
- **decisions:** record v2.0.1-rc.27 follow-up fixes and sync shifted ida.md line refs in ADRs 0016 and 0017 ([a97a87b](https://github.com/nicsuzor/academicOps/commit/a97a87bf79cfb7d413a1f2b355d7dcc97d61c0ee))
- **decisions:** revise ADR 0011 amendment to answer Step 6 REVISE blocking items ([a6c027f](https://github.com/nicsuzor/academicOps/commit/a6c027fba4f842caaa1876133573fd1c8aea7e60))
- **decisions:** revise ADR 0011 proposal per Step 6 review ([efbe20e](https://github.com/nicsuzor/academicOps/commit/efbe20e591893601c10f3513a02aaa1b41e79fd5))
- **decisions:** revise ADR 0012 crew:worker rationale for checking chain ([813e7bf](https://github.com/nicsuzor/academicOps/commit/813e7bf8f1408e73b0115c3f4c889fb19c43b62f))
- **decisions:** revise ADR 0012 proposal for Claude Code session-wide Agent inheritance ([f9da34d](https://github.com/nicsuzor/academicOps/commit/f9da34d8c74ab23b61b794f628d9b86eb03eb7e7))
- **decisions:** revise ADR 0012 proposal per Step 6 review ([881e960](https://github.com/nicsuzor/academicOps/commit/881e9606c6de3cb62fc04f958c148f0dc5267acb))
- **decisions:** revise ADR 0012 to answer Step 6 REVISE blocking items ([7aca232](https://github.com/nicsuzor/academicOps/commit/7aca23276ce9d3a961b7322c069a64474c940c75))
- **decisions:** revise ADR 0015 to Option 2 answering Step 6 and Step 7 REVISE verdicts ([36f91cf](https://github.com/nicsuzor/academicOps/commit/36f91cf04eff35a4ef895b40188e4253ff8a81f8))
- **decisions:** revise ADR 0021 to answer its step 6 REVISE ([16206d6](https://github.com/nicsuzor/academicOps/commit/16206d65936637fa8e7e969d18473bff33f1d8dc))
- **decisions:** revise held ADR 0017 Phase 2 (Changes 8-10), ADR 0019, and ADR 0020 for Step 6 re-review ([44a66d9](https://github.com/nicsuzor/academicOps/commit/44a66d9d0ec99537c3b7aefb4a15af523d21c83b))
- **decisions:** state owner intent on hearsay-check scope in ADR 0017 ([7c6bd4c](https://github.com/nicsuzor/academicOps/commit/7c6bd4c516ae7c4b86f885439fed2d927c95c9e3))
- delete instructions encouraging prohibitions and cross-references outside crew ([33b0056](https://github.com/nicsuzor/academicOps/commit/33b00567d1a9a6b91c06136983a2473897819a22))
- describe the twin's routing as a direction ([94d9dfe](https://github.com/nicsuzor/academicOps/commit/94d9dfe2caad32af65128e90a8e5ad71be0cfdb6))
- **ida:** drop the note that subagents on large jobs may run their own claim checks ([487691e](https://github.com/nicsuzor/academicOps/commit/487691eeda3abec6dfc6f4d1fc664790bb7cea9e))
- **ida:** state the twin's routing and drop self-check exclusions ([7fa4edb](https://github.com/nicsuzor/academicOps/commit/7fa4edb7a6a768ad79f03cc17de3cb6748f862d2))
- **install,ida:** align MCP server name to pkb and note Desktop UUID connectors ([0e9e4f6](https://github.com/nicsuzor/academicOps/commit/0e9e4f6da7514fd5b551802022a14c3c8eab4ab0))
- **library:** say plainly that the plugin's workflow files are seeds for the one workflow store ([8657128](https://github.com/nicsuzor/academicOps/commit/86571288ebfa541292bf907628997fff05acaaaa))
- **library:** scope wf-reconcile step 2's requeue rule to that step ([69fc7c7](https://github.com/nicsuzor/academicOps/commit/69fc7c7ab6ae57960b2105875cf55e1684326a10))
- **readme:** align Telegram HEARSAY_URL note with claims-only contract ([4f4760b](https://github.com/nicsuzor/academicOps/commit/4f4760b1f04a5b56d626d71a2a562f72077eca6e))
- **rules,skills:** apply ADR 0014 equivalent tool-choice ruling ([#3972](https://github.com/nicsuzor/academicOps/issues/3972)) ([6c7f07e](https://github.com/nicsuzor/academicOps/commit/6c7f07e3c7488bb867436cc69b2b5e7b063a210c))
- **specs,crew:** align contracts, specs, and reconciliation with settled v2 boundaries ([#3952](https://github.com/nicsuzor/academicOps/issues/3952)) ([d4764c5](https://github.com/nicsuzor/academicOps/commit/d4764c54bcb221a1b3b1429ac0499c411f15adbc))
- **specs,crew:** reconcile container PKB/output contracts, ADR 0012 live results, and doc discrepancies ([42c3b49](https://github.com/nicsuzor/academicOps/commit/42c3b49b5a934876919ab745684e6d68711fb3d5))
- **specs,tools:** align governed specs and craft standard with ADR 0015 and ADR 0005 ([1737588](https://github.com/nicsuzor/academicOps/commit/1737588cac49f361d2ff27581d438489deadaf1c))
- **specs:** add ADR 0016 on brief use, placement and composition order ([201e486](https://github.com/nicsuzor/academicOps/commit/201e4861508675ddcc6cb0951d590e10ab3dcc0b))
- **specs:** align ADR 0009 line 53 with instruction conformance ([4c462bf](https://github.com/nicsuzor/academicOps/commit/4c462bfa450b82823b69f4cdaf412c4cf76565f2))
- **specs:** align governed specs and accept ADR 0022 after Step 6 PASS ([5330196](https://github.com/nicsuzor/academicOps/commit/5330196b031cb42dbcd01f56a52b2ec79e7e8d70))
- **specs:** narrow MADR 0010 to claims-only Telegram adapter contract superseding 0006 ([2be920f](https://github.com/nicsuzor/academicOps/commit/2be920f4f28fee0a6bf509178f45c5d91d3445cb))
- **specs:** propose MADR 0010 for unified reply and handover checking ([9404a28](https://github.com/nicsuzor/academicOps/commit/9404a28a0df821042ccebda00f14b00683b44a2c))
- **specs:** record instruction conformance in ADR 0016 ([50c401a](https://github.com/nicsuzor/academicOps/commit/50c401ac8f09bcf36615d5cd24e51aba7e80ce32))
- **v2:** align contracts, specs, and MADR 0010 on feat/v2-conformance ([#3952](https://github.com/nicsuzor/academicOps/issues/3952)) ([89602c5](https://github.com/nicsuzor/academicOps/commit/89602c57026939f38332efe73f770a264a195ae7))

### CI/CD

- remove unused @argdown/cli install from pytest workflow ([c05a9fb](https://github.com/nicsuzor/academicOps/commit/c05a9fbfaa4303d70d97b979b179cd36fbeb05be))
- remove unused @argdown/cli install from pytest workflow ([bbf0005](https://github.com/nicsuzor/academicOps/commit/bbf0005d249316b6433d565d236121b6a29aa1d1))

### Build System

- **agy:** add read_url_content and map WebFetch to it ([cf2c47c](https://github.com/nicsuzor/academicOps/commit/cf2c47c2239f8d3963df538afdc0033a7dc1a7e2))
- **ida:** use explicit ida.agy.yaml frontmatter overlay with shared body ([3a19376](https://github.com/nicsuzor/academicOps/commit/3a1937657dabc7d5e62561ccb2502716656dd0ed))

### Miscellaneous

- **github:** delete the learn issue template ([051e14e](https://github.com/nicsuzor/academicOps/commit/051e14e8407c2c2a0cdd9ce022b9568451e7b2e8))
- **github:** drop the learn option from the task template ([1d4680a](https://github.com/nicsuzor/academicOps/commit/1d4680a55aa6bb8fdfcff1f33e67a1d428a593fc))

## [2.0.0](https://github.com/nicsuzor/academicOps/compare/v1.19.0...v2.0.0) (2026-12-16)

### ⚠ BREAKING CHANGES

- replace the Python claim-gate hooks with thin adapters, slim shipped instructions, and prepare a single main trunk ([#3914](https://github.com/nicsuzor/academicOps/issues/3914))

### Features

- **crew:** restore general hearsay check and re-arm brief check ([cb92274](https://github.com/nicsuzor/academicOps/commit/cb922748a114a1a915c1f1dc8405d7efacf2f0af))
- **observability:** enable full-text correlated Claude Code native OTel tracing ([#3909](https://github.com/nicsuzor/academicOps/issues/3909)) ([11b387b](https://github.com/nicsuzor/academicOps/commit/11b387ba59937c65d74f68329cd87a839615a530))
- replace the Python claim-gate hooks with thin adapters, slim shipped instructions, and prepare a single main trunk ([#3914](https://github.com/nicsuzor/academicOps/issues/3914)) ([30e29f6](https://github.com/nicsuzor/academicOps/commit/30e29f674fb08658fd66c9f7503d397fd6b7d729))
- **telegram-group-channel:** add minimal shared-group channel plugin ([#3908](https://github.com/nicsuzor/academicOps/issues/3908)) ([93bb2f1](https://github.com/nicsuzor/academicOps/commit/93bb2f1b9ef11bd6d2ca9771dc0e1d869fd6dbd9))

### Bug Fixes

- **ci,crew:** divert stray main PRs to beta and honour dispatched base (MADR 0004) ([#3910](https://github.com/nicsuzor/academicOps/issues/3910)) ([305037a](https://github.com/nicsuzor/academicOps/commit/305037abb9fd01579ac3520c0d2f9d8da929d541))
- **ci:** retract non-release PRs targeting main via pull_request trigger ([ee8a647](https://github.com/nicsuzor/academicOps/commit/ee8a6477df35f6c72393d809cd278c83b1c48121))
- **crew,ida-telegram:** enforce PKB model policy and remove hardcoded models ([fbcb60c](https://github.com/nicsuzor/academicOps/commit/fbcb60cb829531c975e5070359bd797e369dd252))
- **crew:** add Services server to Stop mcp_tool span hook ([#3906](https://github.com/nicsuzor/academicOps/issues/3906)) ([e11f719](https://github.com/nicsuzor/academicOps/commit/e11f719263e4ea2bbfd89e8f19b3c878fc48882f))
- **crew:** bind hearsay verdict proof to inter-agent messages without new hooks ([#3901](https://github.com/nicsuzor/academicOps/issues/3901)) ([8fd3275](https://github.com/nicsuzor/academicOps/commit/8fd327529a97a26ed31e69622d31d21635a37681))
- **crew:** clarify in-session child-run waiting rule and align dispatch docs ([642beee](https://github.com/nicsuzor/academicOps/commit/642beeeb28e0d1de9e07acbad9f51c9fdb6e1be7))
- **crew:** gate Duet update_message and hearthbot mutations in hearsay gate ([#3899](https://github.com/nicsuzor/academicOps/issues/3899)) ([720b960](https://github.com/nicsuzor/academicOps/commit/720b960c4c69771944b8ad8e3e5c308b1b75891d))
- **crew:** gate Ida Core injection, drop format kickbacks, and standardize pkb_* MCP tools ([#3913](https://github.com/nicsuzor/academicOps/issues/3913)) ([604ab4a](https://github.com/nicsuzor/academicOps/commit/604ab4a43e91c93298fcb4a2c97b69d48691164d))
- **crew:** make verdict --reason-file stdin-only and drop stale-file guard ([#3877](https://github.com/nicsuzor/academicOps/issues/3877)) ([1be1a97](https://github.com/nicsuzor/academicOps/commit/1be1a97bc86f9ff00cfd631bfbc98cc370892e14))
- **crew:** remove retired services Stop hooks and enforce explicit subagent model tiers ([ce827db](https://github.com/nicsuzor/academicOps/commit/ce827db4d80f68aaada58bf20d7fceb4075063de))
- **crew:** remove retired services Stop mcp_tool hooks and align 4-portal MCP refs ([b53b3e8](https://github.com/nicsuzor/academicOps/commit/b53b3e81c83eda05e6906fab0c6f71b4aac33c77))
- **crew:** report missing PKB_MCP_URL on SessionStart without blocking CORE.md ([#3900](https://github.com/nicsuzor/academicOps/issues/3900)) ([236686a](https://github.com/nicsuzor/academicOps/commit/236686a307c88abde22dafea53efa842619a55a4))
- **crew:** require subagents to await child workers before handing back ([95c7d38](https://github.com/nicsuzor/academicOps/commit/95c7d38f6b6b309aa64b714bcfd0d2573ba797ba))
- **crew:** restore bidirectional hearsay brief arming, channel holds, and agy honesty delivery ([1616bfe](https://github.com/nicsuzor/academicOps/commit/1616bfec46c42959ff3cd2d235591d789d5c3085))
- **hearsay:** defer provider selection to hearsay route config ([c3032aa](https://github.com/nicsuzor/academicOps/commit/c3032aa7467f6b020220d4a594cfa92cdf88d126))
- **hearsay:** let hearsay server route config choose provider instead of hardcoding http_api ([7787d73](https://github.com/nicsuzor/academicOps/commit/7787d73ca468726b93afdc5f5a4db316230b62ef))
- **ida-telegram:** remove stale ask-user-question hook sub-test ([#3894](https://github.com/nicsuzor/academicOps/issues/3894)) ([efbcfe2](https://github.com/nicsuzor/academicOps/commit/efbcfe2e44bb4908728ae5274ce8fd32e4dca2fa))
- **release:** restore distribution publishing to main ([#3918](https://github.com/nicsuzor/academicOps/issues/3918)) ([a172b92](https://github.com/nicsuzor/academicOps/commit/a172b9238d6d3c3e98b88de5841bc29b6d92c1d3))
- **review:** align MADR 0001 current-state body and history with route delegation ([9169372](https://github.com/nicsuzor/academicOps/commit/9169372e72406e4b920d1a13c26725d625c43fe8))
- **review:** document required GEMINI_TTS_MODEL in ida-telegram README ([6d1c839](https://github.com/nicsuzor/academicOps/commit/6d1c839a9631d06c516dcb707839f3d23b88b1d9))
- **review:** restore CORE subagent boundary, clean failed dispatches, and filter SendMessage protocol payloads ([8a4e668](https://github.com/nicsuzor/academicOps/commit/8a4e66870e736c8e8d82446e2ed56acd557c43d3))
- **telegram-group-channel:** address PR [#3908](https://github.com/nicsuzor/academicOps/issues/3908) review findings ([#3912](https://github.com/nicsuzor/academicOps/issues/3912)) ([cf7ac29](https://github.com/nicsuzor/academicOps/commit/cf7ac29ce8fe2aa5767367b341ee3c6da1360573))

### Documentation

- **crew,ida-telegram:** align bidirectional brief checks, ultra-short briefs, and telegram-ida gating ([6b4c74e](https://github.com/nicsuzor/academicOps/commit/6b4c74e13be4d9dfa0bfcc14270c2de42b24f5ea))
- **crew,ida-telegram:** tighten operational instructions and prune bloat ([3dc4075](https://github.com/nicsuzor/academicOps/commit/3dc407585556224f936d3f89011bef2975681bee))
- **crew,tools:** build analytical-instrument workbook principle into research guidance ([#3897](https://github.com/nicsuzor/academicOps/issues/3897)) ([503f609](https://github.com/nicsuzor/academicOps/commit/503f6092f1a3eee08bec6b9ba53285831badddb4))
- **crew:** align wf-interactive brief wording with ultra-short rule ([#3893](https://github.com/nicsuzor/academicOps/issues/3893)) ([88bc461](https://github.com/nicsuzor/academicOps/commit/88bc4612df4ea36057939d5050ec3ed4f0d1640b))
- **crew:** drop redundant negative restatement from wf-interactive brief ([#3895](https://github.com/nicsuzor/academicOps/issues/3895)) ([834f3af](https://github.com/nicsuzor/academicOps/commit/834f3af79ef81c4848d37d9553d1a5505dc9aad8))
- **crew:** enforce explicit non-inherited subagent model tiers across harnesses ([16aa4b0](https://github.com/nicsuzor/academicOps/commit/16aa4b0683e39a11cb589dad3ade27ee642fe968))
- **crew:** interactive sessions delegate intensive implementation and review ([#3896](https://github.com/nicsuzor/academicOps/issues/3896)) ([1fd5b75](https://github.com/nicsuzor/academicOps/commit/1fd5b752165c72ed6e68b7850529718b15b350f0))

### CI/CD

- run the pull request pipeline for pull requests into dev ([c5be8bd](https://github.com/nicsuzor/academicOps/commit/c5be8bd793ad0b7f3c37ff8edf98acff82d0177d))

### Tests

- **crew:** add Stop mcp_tool hook for Phoenix span streaming ([#3905](https://github.com/nicsuzor/academicOps/issues/3905)) ([914da90](https://github.com/nicsuzor/academicOps/commit/914da9002059cd678776f78e74fa4ec3967550e0))

## [1.19.0](https://github.com/nicsuzor/academicOps/compare/v1.18.0...v1.19.0) (2026-12-09)

### Features

- **auto-mode:** allow routine commit and push to working branches; state git safety net ([a288adc](https://github.com/nicsuzor/academicOps/commit/a288adcea60727cb56a5ac2f460d6cbfabaa3196))
- **ida-telegram:** advertise list_questions and close_question MCP tools ([cb97481](https://github.com/nicsuzor/academicOps/commit/cb974814bf6e38d532b8bec7e3e23b05f73e8d11))
- **ida-telegram:** advertise list_questions and close_question MCP tools ([6db4082](https://github.com/nicsuzor/academicOps/commit/6db408200845eeb8286cd5a4a6bfbf8251a51f45))
- **ida:** gate polecat capabilities at dispatch and enforce pull sandbox boundary ([77e75ec](https://github.com/nicsuzor/academicOps/commit/77e75ec0e07a4c9074fe530a4c51092f36ae7f3f))
- **worker:** give headless-bare the read_url_content page-fetch tool ([bfae89d](https://github.com/nicsuzor/academicOps/commit/bfae89d9db4445f6a2e7d6c484a03a665a8fcd44))
- **worker:** let headless-bare read pages through the chrome-devtools browser ([d7fe787](https://github.com/nicsuzor/academicOps/commit/d7fe7877d86034dbd9db6f6d819e19187fa3efe5))

### Bug Fixes

- **crew:** forbid queueing SendMessage onto in-flight subagent turns ([5e0c960](https://github.com/nicsuzor/academicOps/commit/5e0c960f0dc6ca20e41a6900f6487a33c11631de))
- **crew:** hearsay sender labels, stale reason refusal, single handback, face Ida delegates ([640a2a5](https://github.com/nicsuzor/academicOps/commit/640a2a5211f52eb854f2bd4286fd41c71cf1cd03))
- **hearsay:** stop _agy_turn_start at prior-turn execution steps on lagged wakes ([f2c04e0](https://github.com/nicsuzor/academicOps/commit/f2c04e062a67af563558827b8ed97555d7646f37))
- **ida-telegram:** add chat_id sign rule and thanks prompt override ([037b625](https://github.com/nicsuzor/academicOps/commit/037b625f84879ad36bbdd10a76f95ca1e3513c87))
- **ida-telegram:** document private-chat close_thread limit and fallback ([482288a](https://github.com/nicsuzor/academicOps/commit/482288af3361f6c7b193720dfaa3fc5eed9dc4fa))
- **ida-telegram:** re-apply create_thread enforcement for new topics on beta ([f256e68](https://github.com/nicsuzor/academicOps/commit/f256e682ff8a1f9845ce11f8d565d7a90eb5a4b3))
- **ida-telegram:** split multi-topic inbound messages into separate threads ([741aee8](https://github.com/nicsuzor/academicOps/commit/741aee8706d59935dabb9060be9af7efd985b957))
- **ida-telegram:** split multi-topic inbound messages into separate threads ([999e11f](https://github.com/nicsuzor/academicOps/commit/999e11f3d416b2b26ca70e391bbed3528e891bd9))
- **ida,ida-telegram:** root-cause failures before blaming tools; fold error details ([#3872](https://github.com/nicsuzor/academicOps/issues/3872)) ([ed27795](https://github.com/nicsuzor/academicOps/commit/ed27795a525a0ba0e0a17063533439dadbf67b52))
- **review:** align crew namespaces, setup script, polecat specs, and docs ([92c7854](https://github.com/nicsuzor/academicOps/commit/92c78548b732c47c7a2330cc5eaf8ab9cf626f7b))
- **review:** label v1.18.0/Option A handlers trace and allow historical paths in refcheck ([f9e658d](https://github.com/nicsuzor/academicOps/commit/f9e658d972065f990f261fa3c7b112b8a3e6c1ea))
- **review:** resolve Gate 2 strategic fit and rule compliance findings ([7fb9fa8](https://github.com/nicsuzor/academicOps/commit/7fb9fa86c433fda8cc6c7866005d757fccced3ae))
- **setup:** install and enable only remaining plugins ([b14ddea](https://github.com/nicsuzor/academicOps/commit/b14ddea4e9e6b5584f8714efeb7e36258fa52a67))
- **tests,tools:** update or remove stale deleted-spec citations ([f37137f](https://github.com/nicsuzor/academicOps/commit/f37137f9b1746aa355dc2e6997c233a3b68b5e15))
- **tests:** point hook tests at plugins/crew after plugin rename ([57ca2dc](https://github.com/nicsuzor/academicOps/commit/57ca2dc2a3639f82d081a86ff6cae245ceb1a9c0))
- **tests:** point hook tests at plugins/crew after rename ([c14111f](https://github.com/nicsuzor/academicOps/commit/c14111fa7abb265b49c891e42f6a583874556168))

### Code Refactoring

- **crew:** make universal workflow templates modular ([619009f](https://github.com/nicsuzor/academicOps/commit/619009ff2ba61f1d71f46e329a9b70967108d28a))
- **crew:** make universal workflow templates modular ([f1d640c](https://github.com/nicsuzor/academicOps/commit/f1d640c02e033d83c627c78026073194f3d966a2))
- **crew:** simplify hearsay gating, deduplicate instructions, and slim auto-mode ([96ef979](https://github.com/nicsuzor/academicOps/commit/96ef979c650e0702ba251fd48f14a7d7afaa3e02))
- **instructions:** thin instruction layer and move practice to workflows ([570d4fa](https://github.com/nicsuzor/academicOps/commit/570d4fa6417efc06d0adc7ba1fd752e31684f99b))
- **plugins,instructions:** consolidate core into crew, strip tools hooks, and thin instructions ([c9fd8fc](https://github.com/nicsuzor/academicOps/commit/c9fd8fcb2da9fb01c9d0c8e8bc94c0f3fd4c487b))
- **plugins:** consolidate crew and craft into ida and strip tools hooks ([0f31a51](https://github.com/nicsuzor/academicOps/commit/0f31a519ce53384d3c1c6de416ff5e19e8af866f))

### Documentation

- **adr:** consolidate and refocus decision records to 15 concise ADRs ([d67cd35](https://github.com/nicsuzor/academicOps/commit/d67cd355fe4ce758bf22ecfaff48ddd2c4d29091))
- **adr:** record all seven dev plugins and deleted plugins in ADR-0032 ([c4f14d1](https://github.com/nicsuzor/academicOps/commit/c4f14d1b9582d2448ac33d2e4437644b9ff1d9f9))
- **agents:** consolidate specs/agents from 16 files to 4 concise specs ([5f46af1](https://github.com/nicsuzor/academicOps/commit/5f46af1deb1cd2da65f7cc619fd3faca87a852fc))
- **decisions:** address Gate 1 review cures for ADR-0032 ([ae5b239](https://github.com/nicsuzor/academicOps/commit/ae5b2391a7d91d1ff96dd755bd5a654063de96c2))
- **decisions:** address Step 3 review findings for ADR-0033 ([1a5d952](https://github.com/nicsuzor/academicOps/commit/1a5d95203b4da0ba8fcb5d12e35427de7ef3755e))
- **decisions:** decide core framework seam and thin instruction layer ([98ea4b5](https://github.com/nicsuzor/academicOps/commit/98ea4b5421bb378e906ca1891509ed44faa9a33d))
- **decisions:** propose ADR-0033 gating polecat capabilities and pull sandbox ([7d8a0b8](https://github.com/nicsuzor/academicOps/commit/7d8a0b845fc10149970953cccd316d508f9f1f80))
- **enforcement:** consolidate specs/enforcement from 11 files to 5 concise specs ([ffaadc3](https://github.com/nicsuzor/academicOps/commit/ffaadc33b9e872a6ef6487e205a8a4e638f482a1))
- **ida:** add hook requirements table comparing v1.18.0 and Option A ([9017acf](https://github.com/nicsuzor/academicOps/commit/9017acf1c7ef54f77e98b93683c4ba8c9a875a1e))
- **specs:** consolidate polecat, observability, future, tools, and research-pipeline specs from 16 to 4 ([ee5e2c8](https://github.com/nicsuzor/academicOps/commit/ee5e2c87b0025d0620a09a1ec7b37461bb9c1812))
- **specs:** slim top-level and meta specs, fix factual drift, drop superseded stubs ([5172227](https://github.com/nicsuzor/academicOps/commit/51722276be6b47d4f47b20dce9755bfd8aa0b3ff))
- **specs:** trim VISION, decisions/INDEX, and ENFORCEMENT-MAP ([b15be99](https://github.com/nicsuzor/academicOps/commit/b15be9941203665d4a0c9e6fb34b4d971a2750d9))
- **telegram:** consolidate specs/telegram from 11 files to 3 concise specs ([fbdb52b](https://github.com/nicsuzor/academicOps/commit/fbdb52b06c1d8b4d06085fc447cc1c3ee6e87ff9))
- **workflows:** consolidate specs/workflows from 12 files to 6 concise specs ([11866ab](https://github.com/nicsuzor/academicOps/commit/11866ab194c548e4779c1933c18c7d610dd5463c))

### Miscellaneous

- restore build/ and align crew plugin and doc references ([6750001](https://github.com/nicsuzor/academicOps/commit/67500010cb8c9e7ff422a6ef1ba12a456d766d6d))

## [1.18.0](https://github.com/nicsuzor/academicOps/compare/v1.17.0...v1.18.0) (2026-12-05)

### Features

- **agents:** enforce subagent delegation and restrict worker callers per ADR-0025 ([c61b3dc](https://github.com/nicsuzor/academicOps/commit/c61b3dcb3ac50f3874ef2a4383c5d883cfe8de40))
- **bundle:** consolidate settled dev PRs (dispatch, hearsay, workflows, rules, cleanup) ([e7faa0e](https://github.com/nicsuzor/academicOps/commit/e7faa0ec0d8b117a1246221f8c90e1cf4c015ce7))
- **crew:** ship agy launcher as Claude-only worker agent ([627283d](https://github.com/nicsuzor/academicOps/commit/627283de29aed057d428e30c93e6651a267a0dbc))
- **crew:** ship agy launcher as Claude-only worker agent and headless-bare profile ([fa48ac0](https://github.com/nicsuzor/academicOps/commit/fa48ac0c874d200418a1ea5c08d68d652c2237b6))
- **ida:** log full judged_text and gate linking metadata on hearsay_verdict spans ([fe5a511](https://github.com/nicsuzor/academicOps/commit/fe5a51115508600f14f49ce3f72b60698f556e42))
- **workflows,enforcement:** remind task, diagnosis, and review workflows to abstract upwards ([453d1bb](https://github.com/nicsuzor/academicOps/commit/453d1bb750bc6450d245f338a0522762b4109217))
- **workflows,rules:** scope tasks to one session, restrict children, route via custodian ([3c18623](https://github.com/nicsuzor/academicOps/commit/3c186230747ce1571fd766df820d89d08a5fa492))

### Bug Fixes

- **adr:** reconcile governing parents, ADR-0008/0009, and surface routing in ADR-0025 ([dc57536](https://github.com/nicsuzor/academicOps/commit/dc57536d5c48b73f643ea39365bb71cb9d74ee75))
- **crew:** narrow rule-change and fix-the-class rules to aOps projects ([1e307c0](https://github.com/nicsuzor/academicOps/commit/1e307c030904f32e26dcfd8939f6fee48847c056))
- **docs:** merge dev and renumber ADR to ADR-0031 to fix CI and INDEX conflict ([95a3758](https://github.com/nicsuzor/academicOps/commit/95a3758f7002483e7c096dd6fa441f89f0abffcd))
- **docs:** tighten services code-mode return budget to &lt;8 KB and require filtered tool search ([#3829](https://github.com/nicsuzor/academicOps/issues/3829)) ([c4170d2](https://github.com/nicsuzor/academicOps/commit/c4170d2ba4c87415977db1e42579d4e7a924f0de))
- **ida,bayard:** restore timer-driven unhandled completion polling and origin_agent dispatch ([eae7110](https://github.com/nicsuzor/academicOps/commit/eae7110f148913b55116ca8513e01b328a0d9f95))
- **ida:** address Copilot review findings on hearsay_verdict spans ([4f01009](https://github.com/nicsuzor/academicOps/commit/4f0100904b92ef3444a140e7c1f278259ac14ed7))
- **ida:** bound standing authority to directed work and the user's own rulings; fold record into ADR-0011 ([b5011ef](https://github.com/nicsuzor/academicOps/commit/b5011ef0c82ed99cde21fde16d7ae3aa9f45bd7b))
- **ida:** bound standing authority to the session project ([422e717](https://github.com/nicsuzor/academicOps/commit/422e7178efb2b18359a761e214dbb43fad0f7091))
- **polecat,workflows:** clarify interactive-only scratch folders and disposable polecat persistence ([680e6f0](https://github.com/nicsuzor/academicOps/commit/680e6f07c0ed1c7ecef9cfb1a6275a754b34c5c0))
- **review:** address Revise 2 defects in wf-task-base, wf-rbg, ENFORCEMENT-MAP, and ADR-0027 ([205a25d](https://github.com/nicsuzor/academicOps/commit/205a25d4c145e60bf0ed3cc1b27e7317747101a1))
- **review:** align learn, reify, workflows, enforcement map, and ADR-0027 ([c528142](https://github.com/nicsuzor/academicOps/commit/c5281425a1a151abea01364a8575621e89f6c623))
- **review:** align No over-engineering and Categorical imperative map rows with wf-rbg step 2 ([7851519](https://github.com/nicsuzor/academicOps/commit/78515194adbbafcbbefd4045548b0dba8924f576))
- **review:** remove stray blank line in ADR-0011 list ([39e9159](https://github.com/nicsuzor/academicOps/commit/39e9159c07cbbe4718769a5bc5ca65baecd26ad8))
- **review:** resolve bundle compliance and quality findings ([a5e74c3](https://github.com/nicsuzor/academicOps/commit/a5e74c385b5957edd23fb76efdb5885270e10e14))
- **review:** resolve scannability, worker persistence, and baked-plugin congruence ([8490121](https://github.com/nicsuzor/academicOps/commit/849012136b525914cff8a966bb0db61bb12cef8f))
- **review:** revert universal ida.md edit and clarify wf-dispatch origin_agent handoff ([30e08cf](https://github.com/nicsuzor/academicOps/commit/30e08cf7b2127fbde7b61553f2e6b4ad7aa4aeef))
- **review:** set ADR-0030 proposed and add sara no-retry/fallback clause ([add7821](https://github.com/nicsuzor/academicOps/commit/add782155ab4e88cab98b82afe0bf59fa80e8acc))
- **review:** simplify ADR-0027 delivery table and clarify enforcement map and wf-rbg wording ([e60159b](https://github.com/nicsuzor/academicOps/commit/e60159bcf1604fad33a6c83bdb8d991a5b865143))
- **review:** sync workflow/valuation specs, fix craft/reify/decompose clarity, update ADR-0025 spec list ([b1cd91a](https://github.com/nicsuzor/academicOps/commit/b1cd91ac0cf9c394ccd694f870a6c2422c3a8d0d))
- **review:** use capability tiers in ida.md and clarify Sara dispatch model rule ([9a06f2b](https://github.com/nicsuzor/academicOps/commit/9a06f2bf5d64c669d40f2e2e06235d650120db6a))
- **sara,ida:** pass AGY_MODEL on dispatch and enforce Ida subagent model tiers ([397aa5f](https://github.com/nicsuzor/academicOps/commit/397aa5fe08a254b993f3b6adff90aefa064d0edd))
- **sara:** restrict polecat AGY_MODEL to Hydrogen ids and map flash aliases ([4ccdb23](https://github.com/nicsuzor/academicOps/commit/4ccdb23b68329dfd3d034e2d17ab0d994ba62c60))
- **workflows:** workers name follow-on work instead of routing it; halt when pauli is unreachable ([cff0dab](https://github.com/nicsuzor/academicOps/commit/cff0dab30620c48f74c7aa71e3f03faec4eec1e1))

### Code Refactoring

- **workflows:** consolidate abstract-upwards rule into wf-task-base with wf-rbg and wf-interactive checks ([ad7885d](https://github.com/nicsuzor/academicOps/commit/ad7885db7e6bbd90abb8053666833bb9c923b7cf))

### Documentation

- **adr-0021:** narrow crew rule-change and fix-the-class scope to aOps projects ([014369b](https://github.com/nicsuzor/academicOps/commit/014369bb2da5c299684b484741bb0d936c4627ca))
- **adr:** add ADR-0023 for Option D micro-portals and off-agy sweep routing ([ec512b4](https://github.com/nicsuzor/academicOps/commit/ec512b4362130f22e4b2a140ed11ac7716c53f9a))
- **adr:** add ADR-0024 for Claude-only worker agent and headless-bare profile ([f419cf5](https://github.com/nicsuzor/academicOps/commit/f419cf5e4fb8bd2fed32f6616925ae96aef5bc4f))
- **adr:** address Step 6 review on ADR-0027 Step 4 and Step 5 checks ([61b2b40](https://github.com/nicsuzor/academicOps/commit/61b2b40ee2be017b6394045b3ff6beeb2eeca22d))
- **adr:** ADR-0025 states why rule 1 covers routine prompts ([0f36108](https://github.com/nicsuzor/academicOps/commit/0f36108af6f28751d56707f3552c77110e8658d3))
- **adr:** propose ADR-0023 bounding standing authority to session project ([b092f6d](https://github.com/nicsuzor/academicOps/commit/b092f6d174934ab3bc138461c95237caa6457f97))
- **adr:** propose ADR-0025 on single-session task scoping and custodian routing ([521fb46](https://github.com/nicsuzor/academicOps/commit/521fb460d8770bc5374adb62c195a8650389df28))
- **adr:** propose ADR-0027 to abstract upwards in task and review workflows ([7759c28](https://github.com/nicsuzor/academicOps/commit/7759c28d274cc3ddefa088cfc1f2ef8d5e7083d7))
- **adr:** renumber to ADR-0027; 0023 is taken on dev ([fcc765e](https://github.com/nicsuzor/academicOps/commit/fcc765e4da804e019a81c3fa436365a568431a5e))
- **adr:** revise ADR-0027 delivery, learn scope, and option analysis ([7363278](https://github.com/nicsuzor/academicOps/commit/7363278a988513181a510f9b9fe73cad6adcce07))
- **adr:** revise ADR-0027 to single-definition workflow placement ([de24c56](https://github.com/nicsuzor/academicOps/commit/de24c563dc2c73b87b33067bcc249685d52d0b17))
- **decisions:** add ADR-0025 restricting generic workers to james ([87fcbbe](https://github.com/nicsuzor/academicOps/commit/87fcbbe95ee7951705eb4d7cd2315c8c4bec6d8b))
- **decisions:** clarify ADR-0025 scope and harness-agnosticism ([d1c69eb](https://github.com/nicsuzor/academicOps/commit/d1c69eb72bceb640fcca32a562eb53370ef0d14c))
- **workflows:** allow writing to overlap analysis in universal research workflows ([ae85c3a](https://github.com/nicsuzor/academicOps/commit/ae85c3aca40d188a471e7bde181d8e5f6fc1d952))
- **workflows:** allow writing to overlap analysis in universal research workflows ([ff0d722](https://github.com/nicsuzor/academicOps/commit/ff0d7224ab1c951e794e23dac328b47e0605ccf7))

## [1.17.0](https://github.com/nicsuzor/academicOps/compare/v1.16.0...v1.17.0) (2026-12-01)

### Features

- **crew,ida:** delegates settle their remit; no agent certifies its own work ([#3813](https://github.com/nicsuzor/academicOps/issues/3813)) ([9430f8b](https://github.com/nicsuzor/academicOps/commit/9430f8b6519f5ac2636829ed47857ebdeee0290e))
- **ida,ida-telegram:** sync user-facing and delegation rules + fix hearsay gate test ([9bf1a62](https://github.com/nicsuzor/academicOps/commit/9bf1a628f40552c080d340b61c48f3c70ed315e3))
- **ida,ida-telegram:** sync user-facing and delegation rules into plugins ([c8167e4](https://github.com/nicsuzor/academicOps/commit/c8167e4486974668089dcda880781cc45f44a351))
- **ida:** restore the Ida twin system and the rule against hearsay (tested as v1.16.1-beta.8) ([b7da839](https://github.com/nicsuzor/academicOps/commit/b7da8396911283ce738a05c044cd7005ec647035))

### Bug Fixes

- **ida-telegram:** use plugin-prefixed agent name ida-telegram:telegram-ida in CORE.md ([c7522a2](https://github.com/nicsuzor/academicOps/commit/c7522a28d6a7f534d9664f1f771459fa02cf6268))
- **ida,ida-telegram:** apply PR [#3821](https://github.com/nicsuzor/academicOps/issues/3821) review fixes ([be76b8a](https://github.com/nicsuzor/academicOps/commit/be76b8a55c762223c0c601f7c94cf01677c2dc97))
- **ida:** remove the outgoing review gate ([c05bb9a](https://github.com/nicsuzor/academicOps/commit/c05bb9a29f742f25ff307776f25793895ff12eb1))
- **release:** never publish a pre-release distribution to main ([#3814](https://github.com/nicsuzor/academicOps/issues/3814)) ([743c213](https://github.com/nicsuzor/academicOps/commit/743c213bbe29fd964ebe768a409373161d45d084))

### CI/CD

- **release:** a manual publish run creates a missing pre-release tag ([#3810](https://github.com/nicsuzor/academicOps/issues/3810)) ([8429638](https://github.com/nicsuzor/academicOps/commit/8429638b9ab04571d2873f5a38c39d4ca7fe2a8b))

### Tests

- **ida:** drop hearthbot reply row; the gate no longer covers it after 9be95cff ([80084e1](https://github.com/nicsuzor/academicOps/commit/80084e138e82cd7e0db96a2320c6104dd8a748ec))
- **ida:** remove stale post_message case from hearsay gate test ([9e4e3bf](https://github.com/nicsuzor/academicOps/commit/9e4e3bfdebf45ded152cc39e0a78ef4b0e22abbd))

## [1.16.0](https://github.com/nicsuzor/academicOps/compare/v1.15.0...v1.16.0) (2026-11-30)

### Features

- **ida,ida-telegram:** carry generic and Telegram Ida rules into plugins ([#3803](https://github.com/nicsuzor/academicOps/issues/3803)) ([b323cca](https://github.com/nicsuzor/academicOps/commit/b323ccaf53b24dd509739522a301d14f1bb86e54))
- **ida:** gate thread and coordinator traffic both ways; purpose-fit review test; assign framework filings ([#3808](https://github.com/nicsuzor/academicOps/issues/3808)) ([0a8a7b5](https://github.com/nicsuzor/academicOps/commit/0a8a7b53673f796881e99bf3a27ceaa742599bbf))

### Bug Fixes

- **argdown-toulmin:** validate with the installed argdown CLI, never install it in-session ([#3796](https://github.com/nicsuzor/academicOps/issues/3796)) ([67e16f2](https://github.com/nicsuzor/academicOps/commit/67e16f2e66c6ff794e4d976b9dd3eb77f9327f68))
- carry the hearsay rule into handback writing and checking outside premise-check ([#3799](https://github.com/nicsuzor/academicOps/issues/3799)) ([6c82160](https://github.com/nicsuzor/academicOps/commit/6c8216018d88be0f3bd4d1a9525800968247e2c5))
- five small fixes from the /learn backlog (labels, redaction, test isolation, review exemption, release_as) ([#3790](https://github.com/nicsuzor/academicOps/issues/3790)) ([b194cd9](https://github.com/nicsuzor/academicOps/commit/b194cd9ffbc89d73582b17e04dc8801bd7025334))
- **ida:** premise-check verdict falls back to a local ledger when tracing is unconfigured ([#3807](https://github.com/nicsuzor/academicOps/issues/3807)) ([1f60c1d](https://github.com/nicsuzor/academicOps/commit/1f60c1d9adc78004b620013b1d1994ee71ba179b))
- **tracer:** name the cause of an OTLP export failure on exporter 1.45 ([#3805](https://github.com/nicsuzor/academicOps/issues/3805)) ([dd10c6f](https://github.com/nicsuzor/academicOps/commit/dd10c6ff3e993cf36a7bfcce4bdd63897b751b50))

### Code Refactoring

- **ida:** one name for the gate (hearsay), report id instead of claim id, no [no claim] exemption ([#3795](https://github.com/nicsuzor/academicOps/issues/3795)) ([c7b71e2](https://github.com/nicsuzor/academicOps/commit/c7b71e2c4dd0d41195c3a51966d0d3d878499f53))

### Documentation

- **argdown:** unify Argdown grammar in argdown-toulmin and scope premise-check to hearsay and review ([#3806](https://github.com/nicsuzor/academicOps/issues/3806)) ([79bb1a9](https://github.com/nicsuzor/academicOps/commit/79bb1a9eb92955fbfa80ae71a033ce912d320a4d))
- **crew:** /pull counts branch work as delivered only once origin shows the commit ([#3804](https://github.com/nicsuzor/academicOps/issues/3804)) ([66f65a2](https://github.com/nicsuzor/academicOps/commit/66f65a2e6fbfe18e1b14688312e08e105fa3c09d))
- **ida:** a mid-level handback carries its basis, not its review procedure ([#3800](https://github.com/nicsuzor/academicOps/issues/3800)) ([bb6d25c](https://github.com/nicsuzor/academicOps/commit/bb6d25ccfefa0f091c5655b7354db50147f28507))
- **ida:** adopt the names-then-record handback layout and typed verdict blocks ([#3802](https://github.com/nicsuzor/academicOps/issues/3802)) ([ea072cc](https://github.com/nicsuzor/academicOps/commit/ea072ccd4d0a31a609a99b954955a858215907c0))
- **ida:** state the hearsay rule in the premise-check skill and the README ([#3798](https://github.com/nicsuzor/academicOps/issues/3798)) ([049d8ab](https://github.com/nicsuzor/academicOps/commit/049d8abcbd62a8750521e7ffc3080a8df856a0bb))

## [1.15.0](https://github.com/nicsuzor/academicOps/compare/v1.14.0...v1.15.0) (2026-11-29)

### Features

- **ida:** add H1 pre-send reminder hook for surface-neutral user-facing tools ([#3781](https://github.com/nicsuzor/academicOps/issues/3781)) ([ee85a3c](https://github.com/nicsuzor/academicOps/commit/ee85a3c4685e997aed08b067e9686ebf821a7723))
- **observability:** migrate MCP prompt hydration to W3C baggage and retire session_id pointers ([28e06fc](https://github.com/nicsuzor/academicOps/commit/28e06fca8232ded0877096910a9ba5bfeaaf8b39))
- **observability:** migrate MCP prompt hydration to W3C baggage and retire session_id pointers ([c1e78c5](https://github.com/nicsuzor/academicOps/commit/c1e78c528df34c53dc72d18b0992edb0325cf36c))
- **premise-check,review:** add AMENDED verifier status and review fix-in-place rule ([9d61341](https://github.com/nicsuzor/academicOps/commit/9d613411544051589979919ea767c9bf96f61b5b))
- **premise-check,workflows,review:** combine [#3773](https://github.com/nicsuzor/academicOps/issues/3773)/[#3771](https://github.com/nicsuzor/academicOps/issues/3771)/[#3769](https://github.com/nicsuzor/academicOps/issues/3769), add AMENDED status, and authorize reviewer in-place fixes ([3d175fd](https://github.com/nicsuzor/academicOps/commit/3d175fd4fc93ceb51edaeb6228f257f31f5a1182))

### Bug Fixes

- **axioms:** no workaround, and the official route must end up working ([#3789](https://github.com/nicsuzor/academicOps/issues/3789)) ([0cac93f](https://github.com/nicsuzor/academicOps/commit/0cac93f3c288664054d070714960547f60e34b39))
- **build:** ship auto-mode.json as a settings fragment a drop-in can load ([#3793](https://github.com/nicsuzor/academicOps/issues/3793)) ([994c88e](https://github.com/nicsuzor/academicOps/commit/994c88e65f5a6903d7f80186fe51a19ba7cd3c85))
- **ida:** spawn subagents unnamed so their children can hand back ([#3794](https://github.com/nicsuzor/academicOps/issues/3794)) ([373d13d](https://github.com/nicsuzor/academicOps/commit/373d13d1ed56129c9fa23aeaaf8b3b91892a0b33))
- **observability:** address compliance and strategic-fit review findings ([dab245d](https://github.com/nicsuzor/academicOps/commit/dab245d4ed419572108d0117e0f0329e2383e7d8))
- **premise-check:** restore proportionality and bar substantive checking ([a7f5472](https://github.com/nicsuzor/academicOps/commit/a7f5472599389337cb78753ecf7faf6df29d1aab))
- **premise-check:** say where --claim comes from, and that --no-claim still needs it ([#3792](https://github.com/nicsuzor/academicOps/issues/3792)) ([d17e8be](https://github.com/nicsuzor/academicOps/commit/d17e8beb9a9d388a6d1ffc3d50f61af41915da13))
- **reify:** delivery and review scale with the risk of the repo and change ([#3791](https://github.com/nicsuzor/academicOps/issues/3791)) ([8fb6b53](https://github.com/nicsuzor/academicOps/commit/8fb6b5363560bc06605be2bfee448dc1f6b6ef10))
- **review:** clarify proportionate axiom carve-out and improve scannability ([ef5129d](https://github.com/nicsuzor/academicOps/commit/ef5129d58cb34cab61869c6502456632e5e25b48))

### Code Refactoring

- **crew,sara:** drop Ida's verification machinery from shared workflows ([c4d4dc4](https://github.com/nicsuzor/academicOps/commit/c4d4dc42ceb8e706fe69129105f7713b10d00f5f))
- **crew,sara:** drop Ida's verification machinery from shared workflows, skills and agents ([c5abc71](https://github.com/nicsuzor/academicOps/commit/c5abc71402ea16c718f3407e85f0d0a3773dace6))
- **plugins:** remove hardcoded review and routing decisions ([#3779](https://github.com/nicsuzor/academicOps/issues/3779)) ([48ec915](https://github.com/nicsuzor/academicOps/commit/48ec9152f11c995e0a1aa3b5addeb18ce547ba2b))
- **workflows:** slim workflow library; no review, test or delivery ceremony in work tasks ([0524457](https://github.com/nicsuzor/academicOps/commit/052445750d77d755c1f3693c6baee19820df9550))

### Documentation

- **polecat:** state the crew dev-ref test loop; drop stale image claims ([#3786](https://github.com/nicsuzor/academicOps/issues/3786)) ([1ab3ac1](https://github.com/nicsuzor/academicOps/commit/1ab3ac179f3d5f69ff121506e205d2ebb2806051))
- **specs:** revise draft spec for in-session workflow execution ([#3778](https://github.com/nicsuzor/academicOps/issues/3778)) ([42c6f55](https://github.com/nicsuzor/academicOps/commit/42c6f5572396b3b69897fd975d61fdb43b8f6871))

## [1.14.0](https://github.com/nicsuzor/academicOps/compare/v1.13.2...v1.14.0) (2026-11-28)

### Features

- **crew:** hard-deny SSH and use of the user's SSH keys in auto mode ([44238fc](https://github.com/nicsuzor/academicOps/commit/44238fca064021e3f7d53157c29f6e07e615b02c))
- **wf-qa:** judge the real artifact, never a stand-in ([4003530](https://github.com/nicsuzor/academicOps/commit/40035302d40928eaa5a70c8f8de9ef1bf3ca3b1d))
- **wf-qa:** judge the real artifact, never a stand-in ([92b78eb](https://github.com/nicsuzor/academicOps/commit/92b78eb8989e2a8ed59d0ddee47ab43d3fbccc52))
- **workflows:** empirical performance reviews run only on observed traces ([116bb06](https://github.com/nicsuzor/academicOps/commit/116bb0640b87d8cbdbd2040ad82b341a9d1b943b))
- **workflows:** empirical performance reviews run only on observed traces ([d6e39b6](https://github.com/nicsuzor/academicOps/commit/d6e39b6322f2436bdb6fcec8ad7684a9dd5c434a))

### Bug Fixes

- **hearsay:** arm the gate on thread reports arriving as wakes ([a0c2f97](https://github.com/nicsuzor/academicOps/commit/a0c2f975ceae526938e70211f98a6aa2d9c65d59))
- **hearsay:** arm the gate on thread reports arriving as wakes ([9d251df](https://github.com/nicsuzor/academicOps/commit/9d251dffca9d31da877126b12be9ece4dfd6aea8))
- **hooks:** defer root SubagentHandback gate arming until report delivery ([223e152](https://github.com/nicsuzor/academicOps/commit/223e1526ecfd42681c2b5a49f538b9b0347fd843))
- **hooks:** defer root SubagentHandback gate arming until report delivery ([5a01f8e](https://github.com/nicsuzor/academicOps/commit/5a01f8ec3fbf693d416fe0198a9935663a193088))
- **ida:** align dispatch skill with polecat server image default and AGY_MODEL ([bd93405](https://github.com/nicsuzor/academicOps/commit/bd934056057b03d21a528c9e3b8debcd35947045))
- **ida:** align dispatch skill with polecat server image default and AGY_MODEL ([65a7465](https://github.com/nicsuzor/academicOps/commit/65a746506c9b3c598de0881d9bc415b4e38420b5))
- **ida:** align subagent hearsay gate arming to single report delivery ([697a20b](https://github.com/nicsuzor/academicOps/commit/697a20b88c057458f5c7128e8e0474deea65fa42))
- **ida:** align subagent hearsay gate arming to single report delivery ([459e8bb](https://github.com/nicsuzor/academicOps/commit/459e8bb7e719907c204a209ca1d1bac08fef1874))
- **ida:** instruct custodian to re-parent notes found under tasks ([a02c709](https://github.com/nicsuzor/academicOps/commit/a02c709b083fa565fd65d29a3564f298f6a6d58e))
- **ida:** instruct custodian to re-parent notes found under tasks ([73a6709](https://github.com/nicsuzor/academicOps/commit/73a6709462229a00f49be5ca9a8878105ef9a673))
- **review:** align hydrate workflow finder spec with writing-specs and rules ([adfeb3c](https://github.com/nicsuzor/academicOps/commit/adfeb3ca2df135a26fb8a37165325a8dd0015544))
- **review:** generalize dispatch container-launch contract ([d4bc38c](https://github.com/nicsuzor/academicOps/commit/d4bc38ce68ee5c470e10cf687e9b1d1a01fbdb60))
- **review:** meet craft length limits and harmonize parent targets ([25ed7e8](https://github.com/nicsuzor/academicOps/commit/25ed7e8f99ce27a813cc6c2525cbbc2180196c75))
- **sara:** prevent sara from forwarding dispatch briefs to peer ([50f4217](https://github.com/nicsuzor/academicOps/commit/50f4217c62b0d9b657d96e70f552c756174c04ab))
- **sara:** prevent sara from forwarding dispatch briefs to peer ([1895458](https://github.com/nicsuzor/academicOps/commit/189545896f54005f798b2f06c406fe36eb4b0978))

### Code Refactoring

- **crew:** move shared startup rules to crew and repoint pull ([89c37c4](https://github.com/nicsuzor/academicOps/commit/89c37c4af3ea8569ea7ad8d1908f6c05fb966183))
- **ida-telegram:** remove question hook, local socket and gateway ([13c85df](https://github.com/nicsuzor/academicOps/commit/13c85df89257e2deac331b01ea2691084e6208f9))
- **otel:** make crew the sole owner of lifecycle tracing; move span pipeline to lib/ ([b729725](https://github.com/nicsuzor/academicOps/commit/b7297250c1be9b994a4a44e24cde953573df6401))
- **plugins:** move agy to crew and argdown-toulmin to ida ([47dfe66](https://github.com/nicsuzor/academicOps/commit/47dfe6693b12304bdff0526bd10859db9ede905a))
- **plugins:** restore argdown/hearsay hooks to ida and fix plugin build ([868fb45](https://github.com/nicsuzor/academicOps/commit/868fb45296f722036dbcd790e557773f6a7a4931))
- **plugins:** split plugins into ida, crew, sara, tools ([73b913c](https://github.com/nicsuzor/academicOps/commit/73b913c56e74883f03c20b228075999fce52c720))
- **review:** align handback, verification, and axioms on contextual judicial review ([ca32520](https://github.com/nicsuzor/academicOps/commit/ca3252076259417255c48d5b13235f8c84cf22e1))
- **review:** align handback, verification, and axioms on contextual judicial review ([a9e7602](https://github.com/nicsuzor/academicOps/commit/a9e7602e4f4806643f0d891524ae01d1efafff74))
- **split:** custodian reifies before dispatch; polecat service writes completions; sara and ida startup text ([11fa107](https://github.com/nicsuzor/academicOps/commit/11fa107fb9cdf31aa24a7a3b4643479c55895327))
- **split:** polecats carry no plugins; reify before dispatch; drop surface detection and rbg references ([80ae066](https://github.com/nicsuzor/academicOps/commit/80ae0665bca24ce5bb021d57a60f0f0353b6241a))
- **split:** sara is polecat dispatch only; routing moves to james; drop the agy skill ([53cbd30](https://github.com/nicsuzor/academicOps/commit/53cbd30a0b94d0c70c0dd7610823ec6f03fe9580))

### Documentation

- **specs:** add hydrate MCP workflow finder spec ([8b370a1](https://github.com/nicsuzor/academicOps/commit/8b370a1bfa04434348d3efc1ba933ac26a4d5eff))
- **specs:** add hydrate MCP workflow finder spec ([749a74d](https://github.com/nicsuzor/academicOps/commit/749a74de18150f7898c3b79a899e951f7ad06ecf))

### Tests

- delete static-check and helper-unit test files ([8f3be6b](https://github.com/nicsuzor/academicOps/commit/8f3be6bc906b49c33cb3a03b812970c7d9b9ea86))
- **split:** repoint tests at the plugins that now hold the behaviour ([af05eda](https://github.com/nicsuzor/academicOps/commit/af05eda37b831d5217efe5d1f765c84268f919d5))

## [1.13.2](https://github.com/nicsuzor/academicOps/compare/v1.13.1...v1.13.2) (2026-11-25)

### Bug Fixes

- **ida-telegram:** default ask_user to Rich Message card without widget fallback ([8f0d1e9](https://github.com/nicsuzor/academicOps/commit/8f0d1e9a3039be979a8d37568e4ab712d576cdde))

## [1.13.1](https://github.com/nicsuzor/academicOps/compare/v1.13.0...v1.13.1) (2026-11-24)

### Bug Fixes

- **hooks:** make premise-check gate notices agent-only and derive blocked action_desc ([25181b5](https://github.com/nicsuzor/academicOps/commit/25181b522d1a8c9d1a8f75581892c00642694c9a))
- **ida:** dispatch polecats by task_id with /ida:pull only ([1a22cde](https://github.com/nicsuzor/academicOps/commit/1a22cde10f65f4e5de190cc35de35f77db5ef86e))
- **review:** prioritize channel-reply action_desc over send_message lookup ([f37211c](https://github.com/nicsuzor/academicOps/commit/f37211ca9709450cd2535388bd493ccee8508b94))

### Code Refactoring

- **ida:** merge supervise into pull and add proportionate fan-out to james ([5b4d2ac](https://github.com/nicsuzor/academicOps/commit/5b4d2ac2405ce8ea42b598a60d357f476ed60115))

### Documentation

- **specs:** sync enforcement specs and map for agent-only gate notices ([e6532ef](https://github.com/nicsuzor/academicOps/commit/e6532efa65d89dfee4505ba73fcc848dc4d47339))

## [1.13.0](https://github.com/nicsuzor/academicOps/compare/v1.12.0...v1.13.0) (2026-11-23)

### Features

- **ida:** stamp origin and pull unhandled completions on timer in /dispatch ([abdea3b](https://github.com/nicsuzor/academicOps/commit/abdea3b6ab98170e10a02749a346d9e70280e137))
- **rbg:** add positive autoMode allow rules and hard_deny outbound email ban ([a46d929](https://github.com/nicsuzor/academicOps/commit/a46d92900069b9426f8b6f275904856fc5cd08d7))
- **rbg:** curate Claude Code autoMode classifier ruleset and decouple from always-on axiom slogans ([e2a9fc3](https://github.com/nicsuzor/academicOps/commit/e2a9fc36f369f5db3cb80e199a6eea434e731f0b))
- **rbg:** decouple Claude Code autoMode rules from always-on axiom slogans ([f9933fb](https://github.com/nicsuzor/academicOps/commit/f9933fb3fdb72364eb03d005666bb4f157411e1f))

### Bug Fixes

- **agy:** collapse to single headless-bare profile and fix PR [#3734](https://github.com/nicsuzor/academicOps/issues/3734) review bugs ([0279c53](https://github.com/nicsuzor/academicOps/commit/0279c53aed14d3baf4e313f9f1d2a0a97219cca9))
- **agy:** collapse to single headless-bare profile and fix PR [#3734](https://github.com/nicsuzor/academicOps/issues/3734) review bugs ([68dbbb8](https://github.com/nicsuzor/academicOps/commit/68dbbb804f2b74ec2f9bc57815b2abe47d87209d))

### Code Refactoring

- **ida-telegram:** remove legacy text reply and entity formatting path ([d90215f](https://github.com/nicsuzor/academicOps/commit/d90215f935e718bd4538d4146616a20c7d70d992))
- **ida-telegram:** remove legacy text reply and entity formatting path ([d5c5e16](https://github.com/nicsuzor/academicOps/commit/d5c5e16a0f7f8a20bf092bf1be4ae3bf801a3268))

## [1.12.0](https://github.com/nicsuzor/academicOps/compare/v1.11.0...v1.12.0) (2026-11-23)

### Features

- **ida:** add low-context agy skill and hookless headless profiles ([0c3b94d](https://github.com/nicsuzor/academicOps/commit/0c3b94d68eed552b221a90a07fdc88bca5a023fd))
- **ida:** add low-context headless agy skill and agent profiles ([ad72547](https://github.com/nicsuzor/academicOps/commit/ad7254739a36e230f8e84b6af4a134127efcc9e9))
- **ida:** modularize headless argdown handback hook and add exploration profile ([d3fe65b](https://github.com/nicsuzor/academicOps/commit/d3fe65b7a3b86ff0508debc05dab7b5ef5c44858))
- **phoenix:** overhaul query templates and remove legacy token-cost script ([026fe80](https://github.com/nicsuzor/academicOps/commit/026fe80bd0ff99270c9299f0a048879f601a0612))
- **phoenix:** overhaul query templates and remove legacy token-cost script ([fc425fb](https://github.com/nicsuzor/academicOps/commit/fc425fbf639ae358daeb541b79c47daab224d5fb))

### Bug Fixes

- **ida,rbg:** drop agent-specific routing from CORE.md ([94de175](https://github.com/nicsuzor/academicOps/commit/94de175f57260e2df183932aaff0cb63bd2f775a))
- **ida,rbg:** remove agent-specific routing from shared instruction text ([1bc1ad1](https://github.com/nicsuzor/academicOps/commit/1bc1ad122bf24c9032cb9d5f61850b296518ad0b))
- **ida:** drop container-dispatch routing from worker-visible text ([a1379d5](https://github.com/nicsuzor/academicOps/commit/a1379d524ea8e0fe9362957e4c54c534fa0611a7))
- **ida:** eliminate twin premise-gate claims and handback pointer false arms ([b210cc0](https://github.com/nicsuzor/academicOps/commit/b210cc07700c96d635b5e4e38849da4284528d08))
- **ida:** prevent twin premise-gate claims and false pointer arming ([1dbffeb](https://github.com/nicsuzor/academicOps/commit/1dbffebe252f7968b86986e9129960069e219ce0))
- **premise-check,agents:** break out embedded premises and restrict all agent-to-agent messages to Argdown blocks ([78585c0](https://github.com/nicsuzor/academicOps/commit/78585c0343d9c7b713971887596278be483f31f4))
- **premise-check,skills:** break out embedded premises and restrict all agent-to-agent communication to Argdown blocks ([6ce191a](https://github.com/nicsuzor/academicOps/commit/6ce191a1a844b7b9166b5336a8d310e60c7cffb6))
- **review:** address strategic-review findings on phoenix skill ([00e80aa](https://github.com/nicsuzor/academicOps/commit/00e80aabf5b14301221cf232228ec0ca78d4133a))
- **review:** address three-lens review of premise-gate hotfix ([3af0c5a](https://github.com/nicsuzor/academicOps/commit/3af0c5ab86d62c5bdb5305df5373f859e2cba193))
- **review:** split multi-hop relay exemplar, unpack dense skill bullets, restore task Durable Facts, and sync headings ([b1ff083](https://github.com/nicsuzor/academicOps/commit/b1ff083f12d67a6ee2dc1f15e4a786ed0ad614b4))
- **skills,workflows:** remove confounding non-Argdown output instructions across peer skills and review workflows ([874cc1d](https://github.com/nicsuzor/academicOps/commit/874cc1d406829dbd8429805d2096d639bd3e3e57))

### Code Refactoring

- **agy-headless:** extract separate agy plugin with lib/ staging and unconditional hooks ([03f0227](https://github.com/nicsuzor/academicOps/commit/03f0227f392ee8b1526e0d80ef20467b0dccefc2))
- **ida:** simplify low-context agy skill to hookless preloadSkills profiles ([9b84a46](https://github.com/nicsuzor/academicOps/commit/9b84a46d4677adfc30c3806cd3cddf6ff46cff4a))

### Documentation

- clarify child tasks are only direct separate steps; no non-task nodes under tasks ([fb0a053](https://github.com/nicsuzor/academicOps/commit/fb0a0531d0ecd3fd4c84359c1711cd1fff165971))
- clarify child tasks are only direct separate steps; no non-task nodes under tasks ([7fcb30a](https://github.com/nicsuzor/academicOps/commit/7fcb30ab9405c4e69253fe90d3056c3e6ec7b262))
- **specs:** sync evidence contract and enforcement scope with atomic premises and Argdown-only inter-agent communication ([17557ab](https://github.com/nicsuzor/academicOps/commit/17557ab0fa05fee615d5029c1675aed025a5fed8))

### Tests

- **premise-check:** load honesty.md dynamically instead of hardcoding retired prose literal ([f1ab9c0](https://github.com/nicsuzor/academicOps/commit/f1ab9c019510c0488aca4939de0c14b4c9639925))

## [1.11.0](https://github.com/nicsuzor/academicOps/compare/v1.10.0...v1.11.0) (2026-11-20)

### Features

- **authority:** count user direction as approval outside invariant boundaries (from [#3685](https://github.com/nicsuzor/academicOps/issues/3685)) ([ab3e724](https://github.com/nicsuzor/academicOps/commit/ab3e72429acb8bb0171ca0241260e35800d3c820))
- **hooks:** retire mechanical premise-check parser and preserve procedural gate ([6213359](https://github.com/nicsuzor/academicOps/commit/6213359bae9656127496c140b9c7a7c49ac99e91))
- **ida-telegram:** add Bot API 10.1-10.4 Rich Messages and HTML Widgets ([9f49ed5](https://github.com/nicsuzor/academicOps/commit/9f49ed5e140cb247e15e1daae0800ffa263564ed))
- **ida,specs:** enforce component weighting across custodian, planning, reconcile, and densify ([034a403](https://github.com/nicsuzor/academicOps/commit/034a403706b7351c123bb2a675a03407cb513cdf))
- **ida,specs:** enforce component-weighted serves hierarchy across intake and supervision ([12d4a71](https://github.com/nicsuzor/academicOps/commit/12d4a719d51f1a6034b686caf37abb658b4480d0))
- **ida:** require source preparation and obligation gating across intake and sweeps ([cd54acd](https://github.com/nicsuzor/academicOps/commit/cd54acdc5d7b3efa833992542e6b5be63aa62dc6))
- **instructions:** adopt non-declining handed-work principle (from [#3723](https://github.com/nicsuzor/academicOps/issues/3723)) ([4ef7763](https://github.com/nicsuzor/academicOps/commit/4ef7763a5cea43a39f7b0ac66b54ebe150351944))
- **phoenix:** add windowed cross-session prompt and reply query (from [#3730](https://github.com/nicsuzor/academicOps/issues/3730)) ([60100e9](https://github.com/nicsuzor/academicOps/commit/60100e96932b27593a57e559cc1d3a7671fdc337))
- **rbg,workflows:** adopt compliance and review-lens principles (from [#3721](https://github.com/nicsuzor/academicOps/issues/3721)) ([b1757ac](https://github.com/nicsuzor/academicOps/commit/b1757ac05955eaff69599551cca9efa4430f6330))
- **workflows,instructions:** consolidate PR lifecycle, post-release boundary, sweep obligation gating, component-weighted serves, and composite parent tasks ([43b0126](https://github.com/nicsuzor/academicOps/commit/43b012642bc01b5e8eb3a7b9f918d836a0cdf491))
- **workflows:** establish consolidated feature-branch PR lifecycle and description check ([86a2719](https://github.com/nicsuzor/academicOps/commit/86a2719f26e2c5b5a56a12c33ca6170d823b81d7))

### Bug Fixes

- **review:** complete post-release user-act boundary across wf-code-task-base, wf-reconcile Step 7, pr-lifecycle, and workflow specs ([9bac9ee](https://github.com/nicsuzor/academicOps/commit/9bac9eee3642d31d25cae6c2ebc6887c3ab8c2b7))
- **review:** reconcile compliance conflicts, QA prompt split, spec sync, and bullet readability ([6d7f5b7](https://github.com/nicsuzor/academicOps/commit/6d7f5b73a105ddcd4e69d5c78da674c0a5b0be31))
- **review:** reconcile post-rebase direction-intake, capability tiers, persona decoupling, and readability ([8cd653b](https://github.com/nicsuzor/academicOps/commit/8cd653bc47b7e7f46e61859c59dd399667f48af5))
- **review:** repair acceptance template grammar and prune out-of-context splices ([5423990](https://github.com/nicsuzor/academicOps/commit/54239908246bf1b9fa7356d8091a63d848ec8ef9))
- **review:** replace unbounded adverb with concrete step bounds in pr-lifecycle spec ([be3c3d4](https://github.com/nicsuzor/academicOps/commit/be3c3d495feb181dfaa9f1a50eb8309ed57a0304))
- **review:** resolve pronoun, routing, current-state, and enforcement-sync slips ([d4977a7](https://github.com/nicsuzor/academicOps/commit/d4977a7dcbca0588613df5e167b3b391cb44226d))
- **review:** standardize pr-lifecycle spec status and bound donor closure in AC-3.2 ([cef196d](https://github.com/nicsuzor/academicOps/commit/cef196d5d4d82b60f890f151b66c4bdafe1d3670))
- **review:** synchronize ADR-0002 index and intake terminology ([e760b79](https://github.com/nicsuzor/academicOps/commit/e760b798ca3c2fcc43c6cc7fb51256232b26b8f3))
- **review:** synchronize edge-taxonomy rule with composite parent task terminology and fix grammar ([458e64c](https://github.com/nicsuzor/academicOps/commit/458e64cdeee6cfb4f72fc51bbe16fc0a9e96a5cf))
- **review:** update task follow-up invariant description in enforcement map ([b9ee880](https://github.com/nicsuzor/academicOps/commit/b9ee880866bbc8224fddee18b30325ace0d42c08))
- **skills:** prohibit task criteria or holds waiting on post-release user acts ([093105e](https://github.com/nicsuzor/academicOps/commit/093105e7b840ad0dae8c38c07a0c9e8b05605c1f))
- **specs:** resolve remaining conflict markers in graph-valuation acceptance table ([c3c7307](https://github.com/nicsuzor/academicOps/commit/c3c73072caa524eeeb0fd0420e2b7d5569c26c18))
- **workflows:** end agent responsibility once release is shipped and user is informed ([8213147](https://github.com/nicsuzor/academicOps/commit/8213147c2b24787ace92fff4aa01e10837e0965c))

### Code Refactoring

- **craft,voice:** preserve authorial public-law voice across craft, personas, axioms, and review workflows ([6e7bc52](https://github.com/nicsuzor/academicOps/commit/6e7bc52fb2c986edd6fa384630eea47e8802bccf))
- **craft:** modularise craft skill and add model-agnostic quality gates ([4f53d93](https://github.com/nicsuzor/academicOps/commit/4f53d930ade66ad4348451c167b83a0d2e4d0189))
- **ida:** deduplicate conceptual query distillation solely to hydrate (from [#3727](https://github.com/nicsuzor/academicOps/issues/3727)) ([70f43a6](https://github.com/nicsuzor/academicOps/commit/70f43a6f61e823561f0000737bf8aeb1fd2ffcb2))
- **instructions:** align axioms, personas, skills, and workflows with administrative-law review ([c6e7ad2](https://github.com/nicsuzor/academicOps/commit/c6e7ad21a1fad11321eea47ec49a223b0bf0a097))
- **instructions:** slim agent personas, CORE files, and project rules; retire non-universal workflows ([25e9b19](https://github.com/nicsuzor/academicOps/commit/25e9b19250d2e3e9bd7a7b44336ecb62e2ed0c8c))
- **instructions:** slim, deduplicate, and generalise agent instructions and workflows ([8decf87](https://github.com/nicsuzor/academicOps/commit/8decf872d6a08b72d3e59419d1eaa97628c8150d))
- **skills:** slim, deduplicate, and generalise plugin and project skills ([9e5350e](https://github.com/nicsuzor/academicOps/commit/9e5350e5f524188522f01bae9cdf21d6ba4ff110))
- **workflows:** slim, deduplicate, and generalise universal workflow templates ([9ba0d3c](https://github.com/nicsuzor/academicOps/commit/9ba0d3cc5cb2769932a8f107ed4a8ab1c33c9e12))

### Documentation

- **diagram:** clarify that arrowheads determine edge direction (from [#3688](https://github.com/nicsuzor/academicOps/issues/3688)) ([19cbfe9](https://github.com/nicsuzor/academicOps/commit/19cbfe9b13922ec434ab399d430038c0a06e17a6))
- **plugins:** remove epic as a node type from skills, agents, and workflow templates ([8be3f81](https://github.com/nicsuzor/academicOps/commit/8be3f81b437bdfbbef7eccb19b6dd024a5fb248a))
- **rules,specs:** remove epic as a node type and describe composite work as parent tasks with children ([b73f737](https://github.com/nicsuzor/academicOps/commit/b73f737e1a522465f2e0f0b3e373f7a251c9a73f))
- **specs,rules:** align ADR-0002, rules, and enforcement map with component-weighted serves hierarchy ([e035904](https://github.com/nicsuzor/academicOps/commit/e035904b86eadb85a6fef0ba9329803a14d3e0d0))
- **specs:** adopt ADR-0003 and align specs and enforcement map ([8f18516](https://github.com/nicsuzor/academicOps/commit/8f18516734fa0447eb4b2e478c17fa35ee0fb22b))
- **specs:** require source preparation and obligation gating in intake sweeps ([f239bd7](https://github.com/nicsuzor/academicOps/commit/f239bd7609ef326c7caa6b442eca2bdbfc9aab87))
- **specs:** synchronise enforcement specs and indexes with instruction cleanup ([ab28ace](https://github.com/nicsuzor/academicOps/commit/ab28ace91105b1f785d27cc5288cfeef68e5ca31))

## [1.10.0](https://github.com/nicsuzor/academicOps/compare/v1.9.0...v1.10.0) (2026-11-20)

### Features

- **axioms,ida,specs:** consolidate glossary axiom, PKB fact lifecycle, premise-check rival hypotheses, and Face-Ida delegation ([9154411](https://github.com/nicsuzor/academicOps/commit/915441105d4c983399851b8a5c97349234d971b2))
- **glossary:** add framework glossary and universal axiom to honour glossaries ([5f88a74](https://github.com/nicsuzor/academicOps/commit/5f88a7484a931ebfd9cecf573ff1c6d9c0f265fa))
- **ida-telegram:** list_threads tool showing which forum threads are open ([feb0331](https://github.com/nicsuzor/academicOps/commit/feb0331bc9ae8ff0c0913f7273c14d7b1d8617dc))
- **ida-telegram:** list_threads tool showing which forum threads are open ([a4340bc](https://github.com/nicsuzor/academicOps/commit/a4340bcbb2d138a43030c0c0befdbff486174fd8))
- **ida,specs:** implement offering, filing, and retiring PKB facts ([b71fc71](https://github.com/nicsuzor/academicOps/commit/b71fc71b8194a7d262802924a239fdde33c0a37d))
- **ida:** add standing problem-level task consolidation and verbatim backup support ([d6d8e5b](https://github.com/nicsuzor/academicOps/commit/d6d8e5bf0fe14e3060a57dfd63e7ffb318ffe3bf))
- **ida:** allow proposing an obvious next step once when answering a question ([4925999](https://github.com/nicsuzor/academicOps/commit/49259996f9f7a89db7aa360d7fe00f57ed6a9709))
- **ida:** allow proposing an obvious next step once when answering a question ([c4ada02](https://github.com/nicsuzor/academicOps/commit/c4ada0256135c86339dc00d66ca4197cf982db7d))
- **premise-check:** require rival hypothesis testing and versioned failure claims ([f19e844](https://github.com/nicsuzor/academicOps/commit/f19e8440a3146ae5472ba699b8493dee07ace09b))

### Bug Fixes

- **daily:** align /daily skill entrypoint with canonical tpl_daily ([4300a8a](https://github.com/nicsuzor/academicOps/commit/4300a8a513a5655a3f19e8674f1153a0c2bca8ce))
- **daily:** align /daily skill entrypoint with canonical workflow template ([f32b819](https://github.com/nicsuzor/academicOps/commit/f32b8195ff532735749de10d6f63e8f2a80e07e1))
- **daily:** trim parenthetical Step 5 summary from /daily skill ([6ea9799](https://github.com/nicsuzor/academicOps/commit/6ea97998439fccfaadee4bc061c791d480d48a14))
- **hooks:** scope premise-check gate per agent slot and fix subagent handbacks ([#3686](https://github.com/nicsuzor/academicOps/issues/3686)) ([11efe6d](https://github.com/nicsuzor/academicOps/commit/11efe6da49e36010434eb489fb3a027a396f5771))
- **ida-telegram:** bound reply and Bot API fetch calls within 30s deadline ([81d6615](https://github.com/nicsuzor/academicOps/commit/81d6615b0821ac67f3d4dd2ba97b18930077bf8b))
- **ida-telegram:** drop invalid top-level isError on JSON-RPC responses and accept string/text buttons ([a2e1b9b](https://github.com/nicsuzor/academicOps/commit/a2e1b9b7cbc2124ded1ce18928ce433ee683af1e))
- **ida-telegram:** list_threads review fixes ([ba25a28](https://github.com/nicsuzor/academicOps/commit/ba25a28e389cb7126fd130ac913a92bed6a9b86d))
- **ida:** enforce worker-satisfiable task criteria across authoring and dispatch ([1e0d1cb](https://github.com/nicsuzor/academicOps/commit/1e0d1cbd964c7872002d71e0aec5a677e1be9ef0))
- **ida:** reconcile face-Ida relay-only delegation lines and require re-review after REVISE ([5564815](https://github.com/nicsuzor/academicOps/commit/5564815f2dffbc15d314c161ea8e072e10bed07e))
- **otel:** clean up hook span naming, attributes, and prompt origin ([2f6578f](https://github.com/nicsuzor/academicOps/commit/2f6578f6b51a32686d91f6ea1aebfb407ed8978c))
- **otel:** clean up hook span naming, attributes, and prompt origin ([d920903](https://github.com/nicsuzor/academicOps/commit/d920903a022661a4cc43978d529e777c10cd41ea))
- **review:** close dispatch composite-task seam and align reify/pauli/dump wording ([4b641b0](https://github.com/nicsuzor/academicOps/commit/4b641b08ff78084b9184906edb66d27722b0ef7c))
- **review:** ensure US-4 user story subject is strictly a human person per process-not-actor ([8356818](https://github.com/nicsuzor/academicOps/commit/83568182b244ab20af468ad17f3bff955c775d08))
- **review:** exclude sender=system from handback prompt classification ([f3aa86a](https://github.com/nicsuzor/academicOps/commit/f3aa86ac51b993f234f992b61c45f9a3f715141e))

### Code Refactoring

- **ida:** replace loose gate terminology across agents and skills ([f02d204](https://github.com/nicsuzor/academicOps/commit/f02d20468f26776e69959cd843374ca4b4f29291))
- **workflows:** align workflow templates and enforcement spec to strict gate usage ([5a09e33](https://github.com/nicsuzor/academicOps/commit/5a09e33ac01b9982ed640ec21e5cef965dab5153))

### Documentation

- **deep-research:** document 10-file attachment limit for Gemini Deep Research ([62a09d0](https://github.com/nicsuzor/academicOps/commit/62a09d071161c3f8d4a349f45f3dd8bc4fb7ddc7))
- **deep-research:** document 10-file attachment limit for Gemini Deep Research ([e8e05ec](https://github.com/nicsuzor/academicOps/commit/e8e05ec46bbb095f1eb6f5beb930abfbd430f274))
- **enforcement:** register Honour Glossaries axiom and regulatory experiment ([0fe99dc](https://github.com/nicsuzor/academicOps/commit/0fe99dc7a51d070fede23a1693f506f7dedd3486))
- **rules:** add project-local rule to name model tiers, not model names ([1c5b517](https://github.com/nicsuzor/academicOps/commit/1c5b51796662c726c366d0bc6912d6908f9a3e93))
- **rules:** add project-local rule to name model tiers, not model names ([6fa7258](https://github.com/nicsuzor/academicOps/commit/6fa72584ea17cf00de88aed8efb805adf8503fa4))
- **specs:** restore open-ended log worth scale in graph-valuation and wf-price-targets ([5361be7](https://github.com/nicsuzor/academicOps/commit/5361be7d7f17d2aab4bf9c2d7966c188daab5dc3))
- **specs:** restore open-ended log worth scale in graph-valuation and wf-price-targets ([8fa6185](https://github.com/nicsuzor/academicOps/commit/8fa6185e17808d7c7fe953788047bea57c41928c))

### Miscellaneous

- publish v1.9.0 distribution to main [skip ci] ([c0b4930](https://github.com/nicsuzor/academicOps/commit/c0b4930cdc8ac93e226134e8d56ba2684f2d956d))

## [1.9.0](https://github.com/nicsuzor/academicOps/compare/v1.8.2...v1.9.0) (2026-11-18)

### Features

- **ida,ida-telegram,specs:** consolidate /phoenix skill, SQLite allowlist, stateless MCP caller session, and dynamic Telegram menus ([#3671](https://github.com/nicsuzor/academicOps/issues/3671)) ([27a3084](https://github.com/nicsuzor/academicOps/commit/27a3084418d9828ef906410f784aec90af864bed))
- **ida:** add phoenix_transcript --since scan and streamline /q delegation ([2567f37](https://github.com/nicsuzor/academicOps/commit/2567f375f12f4ced7e29f17a528d31f10560eca1))
- **phoenix:** price Gemini models in phoenix_token_cost, with long-context tier ([#3676](https://github.com/nicsuzor/academicOps/issues/3676)) ([87ed944](https://github.com/nicsuzor/academicOps/commit/87ed944870d5c49f27dd16f168a7fb4a7c4ceb62))
- **telegram:** add advanced formatting and raise formatted reply allowance to 4000 chars ([98d6f9f](https://github.com/nicsuzor/academicOps/commit/98d6f9f2b54c46d193332cf10a26daf8fc78f184))

### Bug Fixes

- **daily,reconcile:** bound sweep queries, use unprefixed subagents, and enforce single-pass drafting ([90ec573](https://github.com/nicsuzor/academicOps/commit/90ec573d6555ad598d75b6f6055ffdd1c7669071))
- **daily,reconcile:** bound sweep queries, use unprefixed subagents, and enforce single-pass drafting ([caee1cc](https://github.com/nicsuzor/academicOps/commit/caee1cc93d1da24ef2a0f4a3a84477aee5f2d45b))
- **ida-telegram:** 30s deadline for basically-instant MCP tools ([21da0ef](https://github.com/nicsuzor/academicOps/commit/21da0efa6ea1776095ef38e7f98c0125e48b9b6c))
- **ida-telegram:** give basically-instant MCP tools a 30s deadline ([c34014d](https://github.com/nicsuzor/academicOps/commit/c34014dc625a457b1a6f8f46a13576bf9f982cca))
- **ida:** read one Cloudflare Access pair for PKB/MCP and OTLP auth ([8d08333](https://github.com/nicsuzor/academicOps/commit/8d08333e748ed05b52f684e38515d954c784bab1))
- **review:** drop constant-pinning test; README says exempt tools are excluded from the 30s rule ([2509e06](https://github.com/nicsuzor/academicOps/commit/2509e06a2aca0532df0f419513e104034d2c577b))
- **review:** revert unneeded enforcement spec and map edits per rules ([0137945](https://github.com/nicsuzor/academicOps/commit/0137945c65ca9e49c8f1630d7d26d7a2e3697f54))
- **review:** supervise: drop fixed lightweight tier for all reading ([470d216](https://github.com/nicsuzor/academicOps/commit/470d216b158044bb273f9972aef50ac7bd12f4fc))
- **session-trace:** correct cache key and add week-wide harness/model cost rollup ([#3673](https://github.com/nicsuzor/academicOps/issues/3673)) ([456ab50](https://github.com/nicsuzor/academicOps/commit/456ab5014575de8e83a6945f2097f48bb08052b0))

### Code Refactoring

- **ci:** Actions secrets hold the Access pair under its runtime names ([38e5fdf](https://github.com/nicsuzor/academicOps/commit/38e5fdf0c191cd863a09d3227e76813bfdf6510e))
- **ida:** read one Cloudflare Access pair for PKB/MCP and OTLP auth ([59ce199](https://github.com/nicsuzor/academicOps/commit/59ce19906aca082da6184c0a42f37188e46fddc6))

### Miscellaneous

- **session-trace:** merge dev and deduplicate fetch_session_spans SQL routing ([e602875](https://github.com/nicsuzor/academicOps/commit/e6028752527e43ba512fc3da0de0b69bbb446541))
- **workflows:** name capability tiers instead of specific models ([d2f9d72](https://github.com/nicsuzor/academicOps/commit/d2f9d722ce7d1e0f4256fcc7c2da111873340cdc))
- **workflows:** name capability tiers instead of specific models ([fc277fb](https://github.com/nicsuzor/academicOps/commit/fc277fbce3489e9e3f3c647e83e4ef1d147be3d8))

## [1.8.2](https://github.com/nicsuzor/academicOps/compare/v1.8.0...v1.8.2) (2026-11-16)

### Bug Fixes

- **session-trace:** route session.id span queries via indexed joins ([#3642](https://github.com/nicsuzor/academicOps/issues/3642)) ([59438a4](https://github.com/nicsuzor/academicOps/commit/59438a4210bab5b9d80465559edd3acbbac90ec8))

### Documentation

- **workflows:** define default completion workflow with two-task review and single done release ([b169dd3](https://github.com/nicsuzor/academicOps/commit/b169dd3e8780e1eba65f01dfc84e410507987022))
- **workflows:** define default completion workflow with two-task review and single done release ([aa7d8d9](https://github.com/nicsuzor/academicOps/commit/aa7d8d9b5d10d0c48a4f44f23e85065503ce6edf))

## [1.8.0](https://github.com/nicsuzor/academicOps/compare/v1.7.0...v1.8.0) (2026-11-15)

### Features

- **ida,specs:** route related-work searches to Pauli with conceptual queries ([86f53eb](https://github.com/nicsuzor/academicOps/commit/86f53eb42d0f8caf911b5c2fa4addff689d8736a))
- **ida,specs:** route related-work searches to Pauli with conceptual queries ([d2e892f](https://github.com/nicsuzor/academicOps/commit/d2e892fb443f49b4b02d3adfb55a91200d61de46))
- **ida:** stateless MCP 2026-07-28 and top-level caller session_id ([e58d6cc](https://github.com/nicsuzor/academicOps/commit/e58d6cce385323b34ceb3c45c8c9b82941404636))
- **telegram:** gate accept/decline buttons on binary_decision and document decision-fit reply buttons ([49cc6b3](https://github.com/nicsuzor/academicOps/commit/49cc6b30b30698640465e99d22287e345f8da3c3))
- **telegram:** gate accept/decline buttons on binary_decision and document decision-fit reply buttons ([759186a](https://github.com/nicsuzor/academicOps/commit/759186a6277baee6f7b31a3677c92279d5f66b92))

### Bug Fixes

- **hooks:** remove debug spans from ida and cover all events in aops-debug ([0d95be6](https://github.com/nicsuzor/academicOps/commit/0d95be6c66525982b20d9aca584bb86589049909))
- **hooks:** scope prompt hydration, guard agy hearsay turns, and centralize debug spans ([1b213df](https://github.com/nicsuzor/academicOps/commit/1b213df8e22783fa441ceca009a3f2dd2cf621c0))
- **ida:** guard agy _agy_turn_start on invocationNum and fix multi-turn subagent detection ([7d97905](https://github.com/nicsuzor/academicOps/commit/7d97905f2e3107f9d1f9eed33da41e12d83ab428))
- **ida:** scope prompt hydration to top-level ida user and channel prompts ([c0dcbd5](https://github.com/nicsuzor/academicOps/commit/c0dcbd550e9d09c3d7ff94ad0c0474980f50192c))

### Code Refactoring

- **hooks:** consolidate shared dispatch.py into lib/hooks and fix agy agent precedence ([de08ec4](https://github.com/nicsuzor/academicOps/commit/de08ec47b0cab165d1784125b0042d5a3b917e33))

### Documentation

- **rbg:** strengthen no-over-engineering axiom for hard tasks ([c5e3248](https://github.com/nicsuzor/academicOps/commit/c5e324877e65090c3a9ff74c8925e3412db7087f))
- **rbg:** strengthen no-over-engineering axiom for hard tasks ([d7dcd20](https://github.com/nicsuzor/academicOps/commit/d7dcd201a9d8a512c800d102233bcb3161353457))

### Miscellaneous

- **hooks:** align ida and aops-debug dispatchers ([422811a](https://github.com/nicsuzor/academicOps/commit/422811ae1b8b3e12840812cf5ac4e5bf878db76a))
- **hooks:** merge dev into fix/hook-bugs-hydration-hearsay-debug ([7177ccf](https://github.com/nicsuzor/academicOps/commit/7177ccf604a43c25837402c1f033b4e44ebf2b39))

## [1.7.0](https://github.com/nicsuzor/academicOps/compare/v1.6.0...v1.7.0) (2026-11-13)

### Features

- **axioms:** gate external-audience items on user approval across all surfaces ([d3ebbdc](https://github.com/nicsuzor/academicOps/commit/d3ebbdc3c2d0eeb269cd29a133f2161570bf184b))
- **ida,rules:** align agent personas and project rules with supervised epic dispatch ([33996ec](https://github.com/nicsuzor/academicOps/commit/33996ec478f4cdfe9dff3d60e7fbfb117544f608))
- **ida:** move workflow reification into supervised polecat containers and streamline epic dispatch ([a054492](https://github.com/nicsuzor/academicOps/commit/a0544920967b6c3265df998dcbbe52d3a8a5f288))
- **telegram:** add rich media, location, interactivity, draft, and poll send tools ([bb98054](https://github.com/nicsuzor/academicOps/commit/bb9805488167a82d14a65284619746301e27f584))
- **telegram:** add rich media, location, interactivity, draft, and poll send tools ([52427f8](https://github.com/nicsuzor/academicOps/commit/52427f87fc247988a231109976f6c9ab9103494c))

### Bug Fixes

- **build:** remove duplicate premise-check report contract from agy adapter ([5c5a998](https://github.com/nicsuzor/academicOps/commit/5c5a9980a6667daa4569cfd31dcddcd7662c8915))
- **ida-telegram:** restore Details tier storage and instance-aware Mini App routing ([2163c2d](https://github.com/nicsuzor/academicOps/commit/2163c2ddadd34f869fa2b6a05ac235a651c0b741))
- **ida-telegram:** restore Details tier storage and instance-aware Mini App routing ([63d2cb0](https://github.com/nicsuzor/academicOps/commit/63d2cb003b17d08725efdb75424b3a092fdfc548))
- **ida:** make user-run /dump an immediate emergency handover ([b31e123](https://github.com/nicsuzor/academicOps/commit/b31e1232a8911d4850394561ece76add670e326f))
- **review:** align enforcement map pinpoints with actual target lines ([9a471e6](https://github.com/nicsuzor/academicOps/commit/9a471e6c1ffb2806e78fd64f081cbcd1ad44a1b5))
- **review:** align Marsha role wording and require verdict.py in marsha and rbg ([9b9b8f7](https://github.com/nicsuzor/academicOps/commit/9b9b8f7a80e70eb0785ca07dcded533a3ad15973))
- **review:** align q and dispatch trigger descriptions and add reify spec frontmatter ([5e1a5a7](https://github.com/nicsuzor/academicOps/commit/5e1a5a70b89de7ca32b58731165c28b97ec873be))
- **review:** frame harness tool names as examples for cross-harness generality ([10283a1](https://github.com/nicsuzor/academicOps/commit/10283a189c679ee23ab2b76979e0cd5e09f9fcd8))
- **review:** polish Mermaid layout, Mode 1 stop wording, and map pinpoints ([c07675d](https://github.com/nicsuzor/academicOps/commit/c07675dcf5a7d2a6904b2714b6ea8c64b2eeb622))
- **review:** remove coordinator-delegation rule and move Ida delegation boundary into ida.md ([49ab98f](https://github.com/nicsuzor/academicOps/commit/49ab98fae0deb6adebd32a0fab1c358c7e6c1f2b))
- **review:** require verdict.py invocation for all verification judgments in marsha and rbg ([d18e58b](https://github.com/nicsuzor/academicOps/commit/d18e58b7c3d82e8f511fece8fd0674f4a1b06254))
- **review:** resolve sweep deadlock, spec compliance, and role attribution ([056b291](https://github.com/nicsuzor/academicOps/commit/056b291e4767517d54c11901f5a8f6b5e782e661))
- **review:** scrub personal repo names, drop relative links, and clarify 3P scope ([6ed7f63](https://github.com/nicsuzor/academicOps/commit/6ed7f63ee82feb122f6abdc6fdb7e669358ce40b))
- **review:** use harness-neutral return wording in marsha and rbg ([f09adc9](https://github.com/nicsuzor/academicOps/commit/f09adc926dcb4cde9fee393cd528546bbd384176))
- **rules:** reference individual rule files in enforcement map instead of RULES.md ([279ca5f](https://github.com/nicsuzor/academicOps/commit/279ca5f6b2f971391c0c1102059bfcfdea9ecc09))

### Documentation

- **workflows,specs:** synchronize workflow templates, specs, and indexes with supervised epic dispatch ([3c0476f](https://github.com/nicsuzor/academicOps/commit/3c0476f3ac4b5fb2ad467993d7ef63c3316eae7b))
- **workflows:** open worker PRs as draft until independent check passes ([3d31d93](https://github.com/nicsuzor/academicOps/commit/3d31d934c2fe801455cb52cee6a4cc6e656dac3f))

### Miscellaneous

- merge origin/dev (v1.6.0, tool-boundary SSoT) and resolve conflicts ([30175fe](https://github.com/nicsuzor/academicOps/commit/30175fec0776568263f879eae4093e804f9bd0b3))
- merge origin/dev into fix/dump-user-emergency-handover ([424b9b8](https://github.com/nicsuzor/academicOps/commit/424b9b826db77f4aa466454ee536ffa04e7020fd))
- **merge:** integrate origin/dev into feat/supervise-epic-dispatch ([9982031](https://github.com/nicsuzor/academicOps/commit/9982031b9d8913a65ad018c590fece65192d54a8))
- **merge:** merge origin/dev and resolve conflicts in ida, enforcement spec, and enforcement map ([270ee03](https://github.com/nicsuzor/academicOps/commit/270ee0361decc0d6b71fa9537b34bf2b5136441f))
- **merge:** merge origin/dev into feat/supervise-epic-dispatch ([2bb3099](https://github.com/nicsuzor/academicOps/commit/2bb30999f44eac993602e1464317ab05f6b2e908))
- **merge:** resolve conflict in channel-core.ts with origin/dev ([d530ab9](https://github.com/nicsuzor/academicOps/commit/d530ab9aaa91f6838d0aa15712ff1257ba888052))

## [1.6.0](https://github.com/nicsuzor/academicOps/compare/v1.5.1...v1.6.0) (2026-11-13)

### Features

- **ida-telegram:** expose message pinning, batch ops, and reply markup tools to MCP ([89343f1](https://github.com/nicsuzor/academicOps/commit/89343f19b96062d178e4a4850f6357c957a9d389))
- **ida:** add container boundary halt-on-refusal rule to wf-task-base ([3de8293](https://github.com/nicsuzor/academicOps/commit/3de82936ff832baf853c935fde458af586fc0d79))
- **ida:** add container boundary halt-on-refusal rule to wf-task-base ([25e82dd](https://github.com/nicsuzor/academicOps/commit/25e82dde5b0f32c3c852df89635aeb778a133402))
- **instructions:** consolidate persona tool boundaries as SSoT and remove skill duplicates ([0a2d798](https://github.com/nicsuzor/academicOps/commit/0a2d79877b67cca6bda03266fcbc38e0d6283a18))
- **instructions:** consolidate persona tool boundaries as SSoT and remove skill duplicates ([bd23356](https://github.com/nicsuzor/academicOps/commit/bd2335643a6bb5429a0381ee3296780bb153699a))
- **instructions:** guide agents to choose subagent model tiers by task ([e843266](https://github.com/nicsuzor/academicOps/commit/e843266462cf9c01a5050d46e63e5e9f84dac375))

### Bug Fixes

- **cloud:** disable synced plugin copies in setup scripts to prevent duplicate skills ([0b16270](https://github.com/nicsuzor/academicOps/commit/0b1627040c47fe725e8f369e7ebb5eeed6d70c75))
- **ida-telegram:** address strategic review findings on specs, skill, and mirror test ([efcdca1](https://github.com/nicsuzor/academicOps/commit/efcdca1f1f7b1f5f5cd353c9e7bc3b5f870035db))
- **ida-telegram:** expose all Telegram forum-topic thread tools and routing parameters ([23c24a3](https://github.com/nicsuzor/academicOps/commit/23c24a32c012c923da1116ffcd7e5ba3a42fa6cf))
- **ida-telegram:** expose all Telegram thread and message-management tools in MCP ([dfa6636](https://github.com/nicsuzor/academicOps/commit/dfa6636a51bc6cec0024fa6cf057e8454eb230c6))
- **ida-telegram:** tighten thread-tool scope and align skill and specs after review ([9d7e973](https://github.com/nicsuzor/academicOps/commit/9d7e9733d3eb01d98b59a00536eff66221c2a81c))

### Documentation

- **polecat:** remove residual legacy polecat CLI and delivery guard references ([bb2f4ce](https://github.com/nicsuzor/academicOps/commit/bb2f4ce46a32d8369db53791fb53cde5fb364c75))
- **polecat:** remove residual legacy polecat CLI and delivery guard references ([edf0078](https://github.com/nicsuzor/academicOps/commit/edf0078e169021a93bcb88a7c266abb1087b7688))

## [1.5.1](https://github.com/nicsuzor/academicOps/compare/v1.5.0...v1.5.1) (2026-11-12)

### Bug Fixes

- **ida:** remove tools allowlist from pauli frontmatter to restore MCP tools ([53ffc6a](https://github.com/nicsuzor/academicOps/commit/53ffc6aaaebf9880f8ae7ab2675c3bd73ace0e92))
- **ida:** remove tools allowlist from pauli frontmatter to restore MCP tools ([827efa4](https://github.com/nicsuzor/academicOps/commit/827efa430ccedb699aff1c75e03864974439277d))

## [1.5.0](https://github.com/nicsuzor/academicOps/compare/v1.4.0...v1.5.0) (2026-11-12)

### Features

- **agents:** enforce coordinator delegation boundaries for code inspection and test execution ([a7ec0aa](https://github.com/nicsuzor/academicOps/commit/a7ec0aa3e8b5d9be99a55bf9060032f26a40a2ff))
- **agents:** tighten quality reviewer filesystem boundaries and enforce turn-1 target prerequisite ([dbc3f64](https://github.com/nicsuzor/academicOps/commit/dbc3f646d83e5896efb045590966f4ebcaf9786d))
- **enforcement:** consolidate checking-duties division, pre-handback review, and subagent hook enforcement ([7c7a807](https://github.com/nicsuzor/academicOps/commit/7c7a8071b293d40a5e4e1f1aef8422ec351682be))
- **enforcement:** implement subagent hook enforcement and premise-check reforms ([ca56232](https://github.com/nicsuzor/academicOps/commit/ca56232cc42aa3db9d44b53ec7459ffb6a905749))
- **graph:** align specs, workflows, rules, and skills to three-relation model ([70bdb11](https://github.com/nicsuzor/academicOps/commit/70bdb11369328098b2dd51aceee2daebf0e8ca07))
- **helpers:** update bounded helpers to instruction encouragement per Nic voice ruling ([21b97df](https://github.com/nicsuzor/academicOps/commit/21b97dff5ca7e68da69f6a7424d8e3d35a4f7239))
- **ida-telegram:** require telegram skill at startup and reactions on every message in CORE.md ([ceca5a1](https://github.com/nicsuzor/academicOps/commit/ceca5a1e854c01b1bbc0f8f766a4787f105f9bb4))
- **ida:** build face-Ida triage and tracked-request workflow ([6a05684](https://github.com/nicsuzor/academicOps/commit/6a056844b77c1fcbbf2991d85d615625db01a004))
- **ida:** build face-Ida triage and tracked-request workflow ([c289f14](https://github.com/nicsuzor/academicOps/commit/c289f149d52739ae1f15fde8c4f34b1895185400))
- **ida:** consolidate /q-first intake, brief workflow, and task lifecycle gates ([7b0074c](https://github.com/nicsuzor/academicOps/commit/7b0074cb00641785ed44b5d4d642ef484e5b8fc5))
- **ida:** mandate composed workflow assembly for non-trivial user directions ([cedcaf0](https://github.com/nicsuzor/academicOps/commit/cedcaf0d599ec6f3c2c6be0cb06c25a6f93e47a0))
- **ida:** mandate interactive task tracking, topic threading, and PR bundling ([73a23d0](https://github.com/nicsuzor/academicOps/commit/73a23d0382e49b8cf933ccc0005db1d241f8b69c))
- **ida:** state overall strategy prominently in strategize skill ([a808947](https://github.com/nicsuzor/academicOps/commit/a8089472a169885ecd196ff8941dad038ac52595))
- **ida:** state overall strategy prominently in strategize skill ([5c87138](https://github.com/nicsuzor/academicOps/commit/5c871383eb09b97be77cd56ab28968a96dbb7cc9))
- **instructions:** reconcile runtime discrepancies, mandate turn-1 brief verification, and prohibit local log scraping ([99dedc2](https://github.com/nicsuzor/academicOps/commit/99dedc2ce77f45dd93099f53c278ae33fd8c6d6e))
- **learn:** mandate academicOps polecat dispatch and cross-repo task handover ([25c25d6](https://github.com/nicsuzor/academicOps/commit/25c25d6f0ac1eb9545a6a1d8185172dd372f988f))
- **reify:** mandate reporting composed workflow list in output and task appendix ([5499988](https://github.com/nicsuzor/academicOps/commit/54999886c8450a4ee9cc2bba98b2f24f9dcaaade))
- **reify:** mandate reporting composed workflow list in output and task appendix ([e803a92](https://github.com/nicsuzor/academicOps/commit/e803a9200f62210523fd47bdaeb2aa7c08344948))
- **review:** establish checking-duties division and standard pre-handback review ([68f2bfa](https://github.com/nicsuzor/academicOps/commit/68f2bfa39c5265e7ae8858ce37f6b6f8e36ce031))
- **rules:** add change-only recurring jobs and bounded helpers invariants ([fcdbaff](https://github.com/nicsuzor/academicOps/commit/fcdbaff96b29628e4d60e32052be534c625f607f))
- **skills:** implement madr skill in tools core with minimal template and local rules ([eb7b713](https://github.com/nicsuzor/academicOps/commit/eb7b71316acbd06dd840ba27a0bdf7ee38768c3e))
- **skills:** require task refetch and subtask checks in dump, and deduplication search in q ([08a87e6](https://github.com/nicsuzor/academicOps/commit/08a87e69e9335b53ad4af3d729e8abde0698b57c))
- **spec:** distinguish pkb graph edge purposes, formalize hierarchy rules, and enforce edge parsimony ([c8173cd](https://github.com/nicsuzor/academicOps/commit/c8173cd3d8ae63f69f579ab103aee2d64e1e458f))
- **spec:** distinguish PKB graph edge purposes, formalize hierarchy rules, and enforce edge parsimony ([a6561f9](https://github.com/nicsuzor/academicOps/commit/a6561f9726652a1bfa39bfe8110bcea5845ff59b))
- **spec:** incorporate MADR architectural decision records into aops ([3b522b4](https://github.com/nicsuzor/academicOps/commit/3b522b4654b84f74242ee1b8dc6593ffe955d026))
- **specs:** incorporate MADR architectural decision records into aops ([7ac88f1](https://github.com/nicsuzor/academicOps/commit/7ac88f15e670c879c7ebe2364cc26fae53876c84))
- **telegram:** consolidate shared channel core, web mini app, and interaction rules ([a0c4ed0](https://github.com/nicsuzor/academicOps/commit/a0c4ed08eaa7dd9682be07d9baacaae901c866fb))
- **telegram:** implement shared Telegram channel core and transport adapters ([7229390](https://github.com/nicsuzor/academicOps/commit/7229390aee8e8039efdf89be462c74a1f549e20f))
- **telegram:** integrate web mini app transparent returns and interaction rules ([233ace8](https://github.com/nicsuzor/academicOps/commit/233ace82528e8ae6817a50a7b355b8c7bbc9736b))

### Bug Fixes

- **daily:** remove obsolete full-pass contract and align with change-only execution ([a5d8b79](https://github.com/nicsuzor/academicOps/commit/a5d8b7908cbfe63c233e59bcfb0cae7e89425c11))
- **dispatch:** remove future-confirm promises and worker-start tracking ([129c61d](https://github.com/nicsuzor/academicOps/commit/129c61d74fa100d88eb5bc6d973766ebd9639fd9))
- **governance:** resolve axiom review findings on bundle 4 consolidation ([9914c06](https://github.com/nicsuzor/academicOps/commit/9914c067e9b70c9a74aff1c882b16976dab898b0))
- **hooks:** deduplicate premise-check pointer and inject workspace CORE.md in SessionStart ([8146b5b](https://github.com/nicsuzor/academicOps/commit/8146b5b378a96a75194d805eafffd78675390b73))
- **hooks:** make search_the_pkb strictly advisory and suppress failure notifications ([af3aab6](https://github.com/nicsuzor/academicOps/commit/af3aab6738b313648a533c4f4e38496d6e5766fc))
- **hooks:** remove hardcoded handler name check in hook dispatchers and deduplicate ADR index ([e2877a9](https://github.com/nicsuzor/academicOps/commit/e2877a9e62cdfea75e2f8d1f75d9ae333611bc23))
- **hooks:** remove PKB prompt hydration error suppression mechanisms ([03c0692](https://github.com/nicsuzor/academicOps/commit/03c0692d0a0057e8c3882409a901fea3145d85e1))
- **hooks:** update type ignore directive for suppress_errors to satisfy basedpyright ([08993fb](https://github.com/nicsuzor/academicOps/commit/08993fbad9a0d3133f1b6281a4d42651aa179b32))
- **ida:** specify reader rewrites argument for format defects of exited workers ([112e85c](https://github.com/nicsuzor/academicOps/commit/112e85cbdd2225bea0eaf27772bdee880670d211))
- **instructions:** trust error-free writes to framework MCP servers without read-back ([b1bfc13](https://github.com/nicsuzor/academicOps/commit/b1bfc13548e031802cb11b2cddf5e20b28c9aa97))
- **instructions:** trust error-free writes to framework MCP servers without read-back ([aa19e22](https://github.com/nicsuzor/academicOps/commit/aa19e226a311bfd2fadede7b80af46f0fc72cc2c))
- **learn,agents:** eliminate learn route conflict and restrict custodian tool access ([cc4736b](https://github.com/nicsuzor/academicOps/commit/cc4736b34400a61048380b609b449ac99a1e76be))
- **madr:** align ADR-0001 with minimal template, eliminate rule duplication in RULES.md, and update doc-taxonomy ([0261b0c](https://github.com/nicsuzor/academicOps/commit/0261b0ca476e8cc682043fb6e3eae9c39ff11e7d))
- **reify:** resolve strategic review findings on report contract and source categories ([db2ed4c](https://github.com/nicsuzor/academicOps/commit/db2ed4cc518d0fab68c0bc406c01f7e75de9ffc4))
- **review:** align strategic review spec and skill with qualitative marsha role and deduplicate pauli definition ([fab413a](https://github.com/nicsuzor/academicOps/commit/fab413af6829e96c144ee36ffdc112b9ac8fba69))
- **review:** harmonize session handover dump runner in face-ida spec with CORE.md and wf-interactive.md ([cfb0d33](https://github.com/nicsuzor/academicOps/commit/cfb0d3388306e85e59e0300f3ebf0f2701292da3))
- **review:** remediate strategic review findings across specs, templates, and agent instructions ([4cf7e21](https://github.com/nicsuzor/academicOps/commit/4cf7e21d8b2aeb9d614c8b7fbef58b267dd5d0a2))
- **review:** remove duplicate pauli entry and conflicting verdict schema in strategic-review spec ([ef001b0](https://github.com/nicsuzor/academicOps/commit/ef001b0755f996b63722853f617350d02220094e))
- **review:** remove ephemeral plan tags from premise-check test docstrings ([19a66e9](https://github.com/nicsuzor/academicOps/commit/19a66e968df42e91e195de4a028dabc8873a4399))
- **review:** scrub private PKB IDs, align with ADR-0002, and remove transition phrasing ([ff44706](https://github.com/nicsuzor/academicOps/commit/ff44706bc4f063677f49fce0dd82d445bcc50a56))
- **spec:** correct verification coordinates for track-interactive-work rule in enforcement map ([785dea7](https://github.com/nicsuzor/academicOps/commit/785dea711231619d0f8982ebddcd7e4c1477209b))
- **spec:** remediate review findings for MADR specification and reference tests ([4fc6f0a](https://github.com/nicsuzor/academicOps/commit/4fc6f0a9fa034f7c6e521968bc1f319008f0cf0a))
- **spec:** remediate strategic review findings for MADR specification and taxonomy ([3c3d0de](https://github.com/nicsuzor/academicOps/commit/3c3d0de7fb5aa86885da9a4d1072c6e94cb6b222))
- **spec:** scrub private identifiers, align decision representation, and remove transition phrasing ([856b3a8](https://github.com/nicsuzor/academicOps/commit/856b3a8148847f6ea52275b3937bed9bff5e85a0))
- **specs:** decompose in-session lookup criterion and use process roles in face-ida triage spec ([1d60bdb](https://github.com/nicsuzor/academicOps/commit/1d60bdb1503bdcd9b8fad694aaf676871db42e74))
- **spec:** trim MADR spec for length, remove 3P references, and humanize user stories ([6b7b9be](https://github.com/nicsuzor/academicOps/commit/6b7b9bed25d290592e1950ae0c62dfc5f8fe5cf8))
- **telegram:** resolve strategic review findings on data boundaries, tool registry, and delegation ([f3d18c6](https://github.com/nicsuzor/academicOps/commit/f3d18c60e8531b7e799192cdebc0655bb2f58e91))
- **workflows:** restrict interactive task creation to Face Ida and add ceremony-free lookup/dispatch workflows ([ab2ab10](https://github.com/nicsuzor/academicOps/commit/ab2ab101bd1fce7edd533f8fff3a9cbcaea7a12c))
- **workflows:** restrict interactive task creation to Face Ida and add ceremony-free lookup/dispatch workflows ([427de5d](https://github.com/nicsuzor/academicOps/commit/427de5da6dc5d351611987cbca842e31fa13bad9))

### Code Refactoring

- **core:** consolidate framework instructions, coordinator delegation boundaries, and governance rules ([b2c1e05](https://github.com/nicsuzor/academicOps/commit/b2c1e0570f699a4fe87c41167b3fc4f81518c365))
- **instructions:** consolidate universal AGENTS.md, remove CLAUDE.md, and strip [@references](https://github.com/references) ([7012748](https://github.com/nicsuzor/academicOps/commit/7012748b3c69ba68306594f3cb6672a9d2f7cada))
- **instructions:** streamline task status release instructions in dump and wf-handover ([afa88ab](https://github.com/nicsuzor/academicOps/commit/afa88ab484a283badafa444e252074aaafc4401f))
- **skills,workflows:** remove system bug explanations and prescriptive execution mechanics per craft ([496de0c](https://github.com/nicsuzor/academicOps/commit/496de0c3d88f2d56e361e01a34233cfce0189d6b))
- **specs:** remove task status table from specs and retain only instruction updates ([54693f5](https://github.com/nicsuzor/academicOps/commit/54693f5942e4a196adebace5fe16983ff19cf350))

### Documentation

- **core:** establish asynchronous polecat execution and child task defaults ([3a0ce10](https://github.com/nicsuzor/academicOps/commit/3a0ce104a37c4106db54097c8608e28f19fb4200))
- **enforcement:** align prompt hydration quiet failure description with silent error suppression ([bee80e8](https://github.com/nicsuzor/academicOps/commit/bee80e8c07b78ebc2bc5edd0d22fc1575df9506b))
- **remember:** align quality standards with current-state-only ([efbdb6e](https://github.com/nicsuzor/academicOps/commit/efbdb6e944557f452ed7079eb698d43195853085))
- **specs:** add draft specification for shared Telegram channel ([53d9608](https://github.com/nicsuzor/academicOps/commit/53d96087a9ced7490d03ec23479d30008acde1dc))
- **specs:** align specification inventory and prune transient migration specs ([3eb2c0d](https://github.com/nicsuzor/academicOps/commit/3eb2c0df9e4f4bcb65e9a14837096291235432da))
- **specs:** fix Mermaid edge syntax, remove unbounded terms, and align coordinator pinpoint ([92f5e43](https://github.com/nicsuzor/academicOps/commit/92f5e436daa20ac4bb920751fb1caa16b98136ac))
- **specs:** remediate review findings for shared Telegram channel specification ([061e50c](https://github.com/nicsuzor/academicOps/commit/061e50c650eecf79b7188ac29811f78e46314871))

### Tests

- mark subprocess and slow integration tests with integration marker ([cf20970](https://github.com/nicsuzor/academicOps/commit/cf20970c7777ce0786639a3de7c59fb2bc4daa86))
- mark subprocess and slow integration tests with integration marker ([3cec07a](https://github.com/nicsuzor/academicOps/commit/3cec07ab1b3eb1ea8f81efa70c0364b19be5518b))

### Miscellaneous

- **rulesets:** remove obsolete copilot review ruleset record ([18695f0](https://github.com/nicsuzor/academicOps/commit/18695f00c98208eeed6e6bef72533f711456b3d0))

## [1.4.0](https://github.com/nicsuzor/academicOps/compare/v1.3.0...v1.4.0) (2026-11-07)

### Features

- **ida:** groundwork-first decision making on open design choices ([4432f8b](https://github.com/nicsuzor/academicOps/commit/4432f8bc85f23aa0fe9830c612cf3139474b52ce))
- **ida:** groundwork-first decision making on open design choices ([4369edc](https://github.com/nicsuzor/academicOps/commit/4369edc38b154a7d299026cbe1891d7ad468d23f))
- **ida:** route knowledge tasks to custodian and execution to polecats ([3a34ed6](https://github.com/nicsuzor/academicOps/commit/3a34ed6e34c990e09cf39cfe8ec56b291e8b7417))
- **ida:** route knowledge tasks to custodian and execution to polecats ([b74f991](https://github.com/nicsuzor/academicOps/commit/b74f991c5c67efbae18c13c4bd737e74f7838813))
- **observability:** surface telemetry failures across emitters and support configurable session gating ([1774a70](https://github.com/nicsuzor/academicOps/commit/1774a7063b083262f76fda826368f7e6d8abd134))
- **review:** implement reviewer self-fixes for uncontroversial issues ([1d7794d](https://github.com/nicsuzor/academicOps/commit/1d7794dc9894c9f2814fcde801643ca88696f576))

### Bug Fixes

- **observability:** unify OTEL session.id threading across agy, Claude Code, subagents, and MCP calls ([6905763](https://github.com/nicsuzor/academicOps/commit/69057635dd1bc4c45d789cff35f67d3132419fee))
- **observability:** unify OTEL session.id threading across agy, Claude Code, subagents, and MCP calls ([f74304d](https://github.com/nicsuzor/academicOps/commit/f74304da5bd9325be13a807188163ab91b450c73))

## [1.3.0](https://github.com/nicsuzor/academicOps/compare/v1.2.0...v1.3.0) (2026-11-06)

### Features

- **ida:** port deployment delegation and knowledge persistence rules ([ec333db](https://github.com/nicsuzor/academicOps/commit/ec333db65c46cd627b50db226e1a4f702070306b))
- **ida:** treat requested documents as durable PKB documents rather than emails ([b23b332](https://github.com/nicsuzor/academicOps/commit/b23b3325b9bd3947e6f11899a8b52e45d1c54128))
- **ida:** treat requested documents as durable PKB documents rather than emails ([b5f5f51](https://github.com/nicsuzor/academicOps/commit/b5f5f51022d53b31b74f787613ec8e7f22406b53))
- **learn:** propose workflow-first remedies and persist session transcripts ([bc31580](https://github.com/nicsuzor/academicOps/commit/bc315809f7fe9270f5d40f23228e639c0102031f))
- **learn:** propose workflow-first remedies and persist session transcripts ([1b3eb06](https://github.com/nicsuzor/academicOps/commit/1b3eb0612c0262200959bfcdf4cea1b180797c51))
- **rules:** land PKB write ruling and usage basics ([7272dd7](https://github.com/nicsuzor/academicOps/commit/7272dd72c4d3f557653b5e2c9f5baf7988ae6169))
- **rules:** land PKB write ruling and usage basics in agent instructions ([af73094](https://github.com/nicsuzor/academicOps/commit/af73094b08d2353220bfd208b4eb35908e495d4c))
- **workflows:** establish dialectical review as default review across templates and specs ([b545e23](https://github.com/nicsuzor/academicOps/commit/b545e231831275d23cbeb1a16e1418a461b94ebb))
- **workflows:** make dialectical review the default review across templates and specs ([c508225](https://github.com/nicsuzor/academicOps/commit/c50822531fdd6de2d8bd10a17ae939332f9e9bd1))

### Bug Fixes

- **hooks:** resolve plugin version under agy plugin layout in SessionStart ([1a627e6](https://github.com/nicsuzor/academicOps/commit/1a627e6e377627c5db68a470990cf8d1c828c43a))
- **hooks:** resolve plugin version under agy plugin layout in SessionStart ([fac4ac8](https://github.com/nicsuzor/academicOps/commit/fac4ac8cb1489e7088d13a9f6eeb00a99820585f))
- **ida:** confine /decide to cold operational choices and preserve conversational pacing ([59cc723](https://github.com/nicsuzor/academicOps/commit/59cc72340b27960a66f12eafa4a3d83acee38bda))
- **ida:** confine /decide to cold operational choices and preserve conversational pacing ([f69ed96](https://github.com/nicsuzor/academicOps/commit/f69ed9646d58ded415859ed33640e87fe622241e))
- **ida:** resolve symlinked project path and session ID for premise-check verdict recording ([#3543](https://github.com/nicsuzor/academicOps/issues/3543), [#2798](https://github.com/nicsuzor/academicOps/issues/2798)) ([#3545](https://github.com/nicsuzor/academicOps/issues/3545)) ([932443d](https://github.com/nicsuzor/academicOps/commit/932443d35a33cbf442dc9c71cc1ccfb9c99a63b0))
- **ida:** same-turn agy handback capture, idle notice filtering, and --judged-file verification ([#3546](https://github.com/nicsuzor/academicOps/issues/3546)) ([f845fca](https://github.com/nicsuzor/academicOps/commit/f845fcaeaa2c7d0c82eaec47668f5846e003cafa))
- **ida:** use canonical DISPATCHER_MCP_TOKEN_ID and _SECRET across tracer and launchd ([58f33f7](https://github.com/nicsuzor/academicOps/commit/58f33f7ebec5f699dcb82d0dd1146bc85d8f0cf0))
- **specs:** align enforcement map citations and prune redundant row ([af8351e](https://github.com/nicsuzor/academicOps/commit/af8351e62a1d360cec9b54552ebc509bb506fec2))

## [1.2.0](https://github.com/nicsuzor/academicOps/compare/v1.1.0...v1.2.0) (2026-11-05)

### Features

- **agents:** add targeted external-state recheck and read-only gh authority to Pauli ([515acff](https://github.com/nicsuzor/academicOps/commit/515acff1d6fcff4df71eb2d0f53b7035cda72779))
- **agents:** add targeted external-state recheck and read-only gh authority to Pauli ([f05cfea](https://github.com/nicsuzor/academicOps/commit/f05cfeac208326fe39cc6bb11c512504c991db92))
- **core:** add scratch-directory rule and ignore scratch/ ([f1680d3](https://github.com/nicsuzor/academicOps/commit/f1680d354b5406b2e60a3c60ade573c494d47950))
- **enforcement:** design enforcement moves for five coordinator failure classes ([5d09751](https://github.com/nicsuzor/academicOps/commit/5d09751462bc26f6d20cbf89f232b25450d4b514))
- **enforcement:** specify premise-check instruction and refusal tuning for format error reduction ([4bba7be](https://github.com/nicsuzor/academicOps/commit/4bba7be3d8a89ea5a71850476395d9e4d2fb04a6))
- **enforcement:** specify premise-check instruction and refusal tuning for format error reduction ([304eeff](https://github.com/nicsuzor/academicOps/commit/304eeff6ba5015402dc2fbfb8647fc8fed274618))
- **ida-telegram:** implement topic and message management tools ([fea34fc](https://github.com/nicsuzor/academicOps/commit/fea34fc1fff92ff9204bb58bcc8a5de608dc4866))
- **instructions:** require interactive agents to reify substantial in-session tasks ([b7575b6](https://github.com/nicsuzor/academicOps/commit/b7575b6f1b47e81a3d782fd747d6e983a08d2f7b))
- **instructions:** require interactive agents to reify substantial in-session tasks ([f4017fd](https://github.com/nicsuzor/academicOps/commit/f4017fd3948960bf666abca44c00e916bb3c2171))
- **learn:** add standard github issue template and instruct agents to follow it ([7aa772c](https://github.com/nicsuzor/academicOps/commit/7aa772c5368d327f68e9d6b7a4b790f6ee03b861))
- **premise-check:** instruct sender to load skill on argument rejections and refusals ([6909fb7](https://github.com/nicsuzor/academicOps/commit/6909fb71b17711f0338815143f492def941032da))
- **premise-check:** instruct sender to load skill on argument rejections and refusals ([2726da0](https://github.com/nicsuzor/academicOps/commit/2726da07edf8e9aa8d827e3e00971733e2b2f1e5))
- **startup:** build per-plugin CORE.md startup injection hooks ([135b99a](https://github.com/nicsuzor/academicOps/commit/135b99a03a1c62ff1ad5d9ee22b0aa3d9048b7a0))
- **startup:** build per-plugin CORE.md startup injection hooks ([d0ec3c6](https://github.com/nicsuzor/academicOps/commit/d0ec3c6ebac8182da7061c387c00668a6ec6d36d))
- **telegram:** add create_thread tool to open forum topics ([44fd25f](https://github.com/nicsuzor/academicOps/commit/44fd25fcee0d9f49e342ad1284eb80bfae1a6c4f))
- **workflows:** support sweep task queuing and move-along fan-out trial ([1ac85d9](https://github.com/nicsuzor/academicOps/commit/1ac85d99601627c0fe50a29607a1a855d091b636))

### Bug Fixes

- **enforcement:** redact private PKB note identifier from premise-check spec ([e26ddf8](https://github.com/nicsuzor/academicOps/commit/e26ddf8a995b66dfa13afaba66359986b779af09))
- **enforcement:** remove workflow rows from enforcement map ([7210f00](https://github.com/nicsuzor/academicOps/commit/7210f00d0646abd50da38e8c82cca579c2737b0c))
- **ida-telegram:** remove internal PKB identifiers from code comments and tests ([3d85391](https://github.com/nicsuzor/academicOps/commit/3d853919ffc9dad6401d848eb5ef7c4602d9ce55))
- **ida:** separate fire-and-forget dispatch turns from completed-worker checks and keep lookups in-turn ([03950da](https://github.com/nicsuzor/academicOps/commit/03950da2338f0e7c7abf03254b6bc3e693600c37))
- **ida:** separate fire-and-forget dispatch turns from completed-worker checks and keep lookups in-turn ([99ca701](https://github.com/nicsuzor/academicOps/commit/99ca70160c4d8392ceee92c41bd9e98c201a8217))
- **instructions:** replace mutual-blocking modelling of options with alternative links ([2e01836](https://github.com/nicsuzor/academicOps/commit/2e01836f28b5aef06a88a19e1a07490d7b8d13b1))
- **instructions:** separate forks into alternative option nodes only when decomposed further ([1b1a4ce](https://github.com/nicsuzor/academicOps/commit/1b1a4ce20780c21a46076d4c9120ec64c76d19e2))
- **review:** resolve RBG compliance findings on test style and index fidelity ([805649c](https://github.com/nicsuzor/academicOps/commit/805649c7097d4281c1f78463401aa372b6797af0))
- **session-trace:** remove non-existent spans.project_name from Recipe A0 and clarify turn limits ([e2719d3](https://github.com/nicsuzor/academicOps/commit/e2719d3e46930e3bb565c5225ec5dd6859763f19))
- **session-trace:** remove non-existent spans.project_name from Recipe A0 and forbid ad-hoc SQL turn clustering ([4e4831a](https://github.com/nicsuzor/academicOps/commit/4e4831af9d3ff35a880b3e3ce56761800e6427ea))
- **specs:** remove project-local scratch rule from global enforcement map ([1be522c](https://github.com/nicsuzor/academicOps/commit/1be522cd11b3e2b6718814a16ae2de5f95b29d57))
- **workflows:** ensure publish script removes legacy workflows and upload steps from main ([70431ca](https://github.com/nicsuzor/academicOps/commit/70431ca0ce4731416de00473152be43126ceb318))
- **workflows:** ensure publish script removes legacy workflows from main ([eb59a68](https://github.com/nicsuzor/academicOps/commit/eb59a68e3319c7a7890e5f9f93d975a049c3875c))

### Code Refactoring

- **learn:** move issue template to .github/ISSUE_TEMPLATE and revert enforcement map ([be3986a](https://github.com/nicsuzor/academicOps/commit/be3986a3bead13325dc868adb4b9250c6ac0ed45))

### Documentation

- **enforcement,specs:** restrict enforcement map to axiom-derived universal rules and require human user stories ([3b85997](https://github.com/nicsuzor/academicOps/commit/3b859978e21ba325ae9c9fc73c84dc750bdd5e5e))
- **enforcement:** address review comments on coordinator failure spec ([0e120f3](https://github.com/nicsuzor/academicOps/commit/0e120f378b15d253b202e9c06a74f781fda52964))
- **enforcement:** require full spec and filed escalation history for hooks and mechanical enforcement ([ea5adbf](https://github.com/nicsuzor/academicOps/commit/ea5adbfc5beac5730e2a4197c7cd75a1cb824085))
- **enforcement:** require full spec and filed escalation history for hooks and mechanical enforcement ([1bcfc4d](https://github.com/nicsuzor/academicOps/commit/1bcfc4d568daaa9bf12d4445662c823528abfdb8))
- **enforcement:** retire specs and map rows per framework-only enforcement design ([f1efe91](https://github.com/nicsuzor/academicOps/commit/f1efe91741be8a92a6112b2b6d3416d328898839))
- **enforcement:** retire the specs and map rows listed in the framework-only enforcement design ([51fd4ac](https://github.com/nicsuzor/academicOps/commit/51fd4ac14f91e6fd6c10c90608586272fcedb7b7))
- **enforcement:** specify PR review compliance and RBG verdict enforcement ([e84692d](https://github.com/nicsuzor/academicOps/commit/e84692dbf23d60dfc158e2861c3fb36f523c2eb3))
- **spec:** align default planning workflow so specs reach dev with code ([fab2a70](https://github.com/nicsuzor/academicOps/commit/fab2a700ee74d5057f44bacf6656bbe3fbf12274))
- **specs:** format AC-2.1 and AC-5.3 as Given/When/Then ([535ce72](https://github.com/nicsuzor/academicOps/commit/535ce72190d90940a995fee7ef1ddaa100426aca))
- **specs:** refer to the user generically instead of personal name ([c49328a](https://github.com/nicsuzor/academicOps/commit/c49328a906800c4b3b1918a912fe87a4d6fc61cb))
- **specs:** refer to the user generically instead of personal name ([f61efff](https://github.com/nicsuzor/academicOps/commit/f61effffd4c7f836c95dd22ac91c13643162167f))
- **specs:** rewrite external-state-recheck user stories for the human user and align enforcement map extract ([844ad89](https://github.com/nicsuzor/academicOps/commit/844ad898ad3ce7a4306e292cdf3eb00b821addc7))
- **specs:** shorten specification standard to one-read size and align Mini App spec ([2f316c5](https://github.com/nicsuzor/academicOps/commit/2f316c513751f308c99c0a550a783e8b5f98e774))
- **specs:** specify decision-queue boundaries, pacing, and design exploration ([6c5ee32](https://github.com/nicsuzor/academicOps/commit/6c5ee324489cadbb84a8c5b7e75bb5aee036a36a))
- **specs:** specify decision-queue boundaries, pacing, and design exploration ([c186a1b](https://github.com/nicsuzor/academicOps/commit/c186a1ba2882940325f6d0fbf6b344ba7c8366a3))
- **specs:** specify targeted external-state recheck and read-only query authority in Pauli ([30c54d8](https://github.com/nicsuzor/academicOps/commit/30c54d8dfb20234c371addf17b16d4019c64b9a1))
- **specs:** state the james.md and no-new-gates choices as plain spec, without user rulings ([571faae](https://github.com/nicsuzor/academicOps/commit/571faae2f5a5060dab1203818f87a03d296b79eb))
- **workflows:** resolve dialectical review findings across planning spec and templates ([f89752c](https://github.com/nicsuzor/academicOps/commit/f89752c9ddc9852aab8a386db1693b428cc91bf8))

### Miscellaneous

- merge origin/dev and resolve workflow template conflicts ([524e0a6](https://github.com/nicsuzor/academicOps/commit/524e0a6a8c9b9314452b2f96a51236d94b2ba039))
- merge origin/dev into feat/coordinator-enforcement-design ([1dd0c87](https://github.com/nicsuzor/academicOps/commit/1dd0c87605aa54104b7f1dc8fbb9a15e18f02827))
- merge origin/dev into polecat/aops_08c442de and align enforcement map with axiom-only rule ([8e40be8](https://github.com/nicsuzor/academicOps/commit/8e40be815817836b8067bc02880fd68a59eb3b5a))
- **session-trace:** merge origin/dev and resolve conflicts in SKILL.md and sql-recipes.md ([ba80d42](https://github.com/nicsuzor/academicOps/commit/ba80d42e146175bae2db12cc1a4546d564c96853))
- **specs:** merge origin/dev () and retain both new agent spec index entries in specs/README.md ([30d7929](https://github.com/nicsuzor/academicOps/commit/30d7929290329699acdb10e31085e02e8946b5f1))

## [1.1.0](https://github.com/nicsuzor/academicOps/compare/v1.0.1...v1.1.0) (2026-11-04)

### Features

- **ida:** add dump triggers for operational faults and major finds ([2592b09](https://github.com/nicsuzor/academicOps/commit/2592b09b78aec7282e719ae68b396f6c3af9efcd))
- **ida:** specify and implement dump triggers for operational faults and major finds ([5763897](https://github.com/nicsuzor/academicOps/commit/5763897b61ddbe07d3fa0a22fbf03a46ca9e6094))
- **startup:** design per-plugin CORE.md startup injection ([352dda0](https://github.com/nicsuzor/academicOps/commit/352dda0e064cb4eab6912789d64b66da86fdd7b6))

### Bug Fixes

- **ida-telegram:** ensure null sendReply result surfaces as explicit failure ([d8a0de0](https://github.com/nicsuzor/academicOps/commit/d8a0de09ed797be95653465430655e7b943c6862))
- **ida-telegram:** route unthreaded replies to inbound message and verify outbound thread ([44e9bee](https://github.com/nicsuzor/academicOps/commit/44e9bee2d9141d3f02ea25a652e07d15bea37cbe))
- **ida-telegram:** route unthreaded replies to inbound message and verify outbound thread ([c2a77a0](https://github.com/nicsuzor/academicOps/commit/c2a77a047e2ea4e35ca190ed834829ebc94049d6)), closes [#3462](https://github.com/nicsuzor/academicOps/issues/3462) [#3463](https://github.com/nicsuzor/academicOps/issues/3463)
- **premise-check:** keep the orphan-conclusion refusal under a block waiver; read "So" only as a connective ([6fb6ab5](https://github.com/nicsuzor/academicOps/commit/6fb6ab5922324007c7d97594bd889861cf974633))
- **premise-check:** refuse a PASS that relies on a conclusion no inference bar yields ([f1359c5](https://github.com/nicsuzor/academicOps/commit/f1359c52e93593b4397b4c70107245b8e2fea187))

### Documentation

- **specs:** add Ida deployment startup rules migration spec ([2784e64](https://github.com/nicsuzor/academicOps/commit/2784e64ebd3d51c4fc57572133c9dc3a27789686))
- **specs:** extend knowledge base facts spec with archive, one-note, and learn filing rules ([109aca3](https://github.com/nicsuzor/academicOps/commit/109aca39e3b9b0349bc829688627c7721bb205f7))
- **spec:** specify default planning workflow for repo specs and task-graph plans ([4088b42](https://github.com/nicsuzor/academicOps/commit/4088b42aaa512895b5d476a885a74007648d2bd2))
- **specs:** redact private domain from dump triggers spec and polish custodian wording ([5655e5c](https://github.com/nicsuzor/academicOps/commit/5655e5c50388087aac059f7442e388d09accc5ce))
- **specs:** resolve strategic review findings for dump triggers spec ([fa8d890](https://github.com/nicsuzor/academicOps/commit/fa8d89061468562106a90872f9d0d587bb69e01e))
- **specs:** retarget release/v1.0-rc0 references to dev ([77d7df1](https://github.com/nicsuzor/academicOps/commit/77d7df157d9a9b1ee0670a3fa7c9a22847a54162))
- **specs:** retarget release/v1.0-rc0 references to dev ([4f9020b](https://github.com/nicsuzor/academicOps/commit/4f9020bb9e5587c9bc0c93d2b0e4ecf12b62446e))
- **specs:** specify dump skill triggers for operational faults and major finds ([a1016ad](https://github.com/nicsuzor/academicOps/commit/a1016ad44c54a9a101a0dfbdfd275c2c0494b8f8))
- **specs:** specify premise-check load instructions in argument rejections ([3dec986](https://github.com/nicsuzor/academicOps/commit/3dec9868972f02ee92440bce728c7e652dffde5f))
- **specs:** update default planning to treat draft to ready transition as approval ([526878e](https://github.com/nicsuzor/academicOps/commit/526878ef95d6b7777b3a6dde900f38b7e5f83d46))

## [1.0.1](https://github.com/nicsuzor/academicOps/compare/v1.0.0...v1.0.1) (2026-11-04)

### Bug Fixes

- **premise-check:** let checkers record a format slip without calling it a reasoning flaw ([35583ea](https://github.com/nicsuzor/academicOps/commit/35583eac67bb658c888a18e863af369cab3c1fdb))
- **premise-check:** let checkers record a format slip without calling it a reasoning flaw ([e18cc0a](https://github.com/nicsuzor/academicOps/commit/e18cc0a868ede719bf572be75c861d089383da5e))
- **release:** drop the 1.0.0 version pin and target dev ([7f97bc4](https://github.com/nicsuzor/academicOps/commit/7f97bc44b3b9be10d22128b9679484e05893f7e7))
- **release:** drop the 1.0.0 version pin and target dev ([e6ba0ac](https://github.com/nicsuzor/academicOps/commit/e6ba0acd79f50fcdf9af80f5eb3ecf5167e1c55b))

### CI/CD

- **release:** restrict release-please workflow trigger to dev ([aa47740](https://github.com/nicsuzor/academicOps/commit/aa477401a97628d575f676bd40c6acbeae32add2))
- **release:** restrict release-please workflow trigger to dev ([8a8f16d](https://github.com/nicsuzor/academicOps/commit/8a8f16dcc8de2a626b3a619c2ad3079b98a44a59))

## [1.0.0](https://github.com/nicsuzor/academicOps/compare/v1.0.0...v1.0.0) (2026-11-04)

### Documentation

- **specs:** specify loop-closing options and direct-webhook architecture in dashboard integration spec ([0fc5116](https://github.com/nicsuzor/academicOps/commit/0fc5116cf82ebe84638d495874375b8e4324f002))

### Miscellaneous

- **release:** merge release/v1.0-rc0 into dev ([91be947](https://github.com/nicsuzor/academicOps/commit/91be94710e3cb65f3e3beb818e60145a76379cbb))

## [0.10.26](https://github.com/nicsuzor/academicOps/compare/v0.10.25...v0.10.26) (2026-10-23)

### Features

- **ida:** add proportionality check to Pauli queuing and Ida requests ([5f724a0](https://github.com/nicsuzor/academicOps/commit/5f724a0ee48e5fc6fa3f694e7c4d32013c78c859))
- **ida:** add proportionality check to Pauli queuing and Ida requests ([14f6d37](https://github.com/nicsuzor/academicOps/commit/14f6d3716443d62098f8b074fd987699ad47793b))
- **ida:** report-argument standard, Level B recorder, gate and telemetry ([#2975](https://github.com/nicsuzor/academicOps/issues/2975)) ([87e8375](https://github.com/nicsuzor/academicOps/commit/87e83757af57d89d91c629c7df52003ae1601c6a))
- **instruction-text:** restate user words by meaning and distinctions, not verbatim ([d5a9dd0](https://github.com/nicsuzor/academicOps/commit/d5a9dd035c956773b4e84dfbe9d4e2a81998aa8d))
- **instruction-text:** restate user words by meaning and distinctions, not verbatim ([20cd633](https://github.com/nicsuzor/academicOps/commit/20cd6336b1a515d039c58071a26cfff17b602528))
- **reify:** reconcile task word limit with inlined composite steps ([defbe56](https://github.com/nicsuzor/academicOps/commit/defbe563108d525c36855462a55f192fa7835bbe))
- **reify:** reconcile task word limit with inlined composite steps ([84308fd](https://github.com/nicsuzor/academicOps/commit/84308fd2f388e7edb000fbbde1fdb393a5219b20))
- **release:** reject unparseable Python package versions before tagging or publishing ([#3061](https://github.com/nicsuzor/academicOps/issues/3061)) ([0f3a528](https://github.com/nicsuzor/academicOps/commit/0f3a528f886ab3c163df32911d2a131eae8c39c9))
- **session-trace:** read Phoenix URL and project from PHOENIX_MCP_URL and PHOENIX_MCP_PROJECT ([1d21ef0](https://github.com/nicsuzor/academicOps/commit/1d21ef0c63c4ced16fdb1bce662b4593243d30cb))
- **session-trace:** read Phoenix URL and project from PHOENIX_MCP_URL and PHOENIX_MCP_PROJECT ([763f88c](https://github.com/nicsuzor/academicOps/commit/763f88c870dd3010c163b7f00a6acf6d9c568f19))
- **workflow-library:** wf-keep-analysis-data -- keep intermediate data of long-running analyses temporarily when costly to collect ([29cddbd](https://github.com/nicsuzor/academicOps/commit/29cddbd1b252023a26f2e40fcd40317888cac142))
- **workflow-library:** wf-keep-analysis-data for long-running analyses ([88cf67f](https://github.com/nicsuzor/academicOps/commit/88cf67fcdcc6688960c7cb9ee2f1d7c79f5990e5))

### Bug Fixes

- **ida-telegram:** resolve six verification defects ([#2932](https://github.com/nicsuzor/academicOps/issues/2932)) ([bb6ebf8](https://github.com/nicsuzor/academicOps/commit/bb6ebf8a963937ec4c5c8be8ad593161d33350a6))
- **ida:** close [#2811](https://github.com/nicsuzor/academicOps/issues/2811) QA defects in ida/sara split and verdict gate ([#2981](https://github.com/nicsuzor/academicOps/issues/2981)) ([b46e004](https://github.com/nicsuzor/academicOps/commit/b46e0049360c1e66981f1cba49c77e52324fecbc))
- **ida:** fire the hearsay reminder only on a completed subagent result, and guard the gate against spawns ([e1ddd3f](https://github.com/nicsuzor/academicOps/commit/e1ddd3f0954bdaee062a20eea5142fcc1e6d9424))
- **ida:** key foreground dispatch on a completed result, not tool_input ([c1a1a2b](https://github.com/nicsuzor/academicOps/commit/c1a1a2bc66999233538d939f260e9d3f80eb6f8b))
- **ida:** one report channel from launched subagents ([f0172ef](https://github.com/nicsuzor/academicOps/commit/f0172ef1b48e9a32b7398fca020db98433ef38f0))
- **ida:** one report channel from launched subagents ([13d26c7](https://github.com/nicsuzor/academicOps/commit/13d26c7cd8c74a2c6cde2d96dea00632fa5d8046))
- **specs:** deduplicate Pauli proportionality check in ENFORCEMENT-MAP ([0f228a0](https://github.com/nicsuzor/academicOps/commit/0f228a02c56afda70047d07c0f040bd2d4665562))

### Documentation

- state what academicOps is in the README and package description ([c9344f9](https://github.com/nicsuzor/academicOps/commit/c9344f940beb9aedb39134e1c60eb54bd2a56c4c))
- state what academicOps is in the README and package description ([27023ea](https://github.com/nicsuzor/academicOps/commit/27023eabf24dc13ed040ecd29a027b77980d9948))

### Tests

- **ida:** a spawn acknowledgement fires no hearsay reminder ([e3e7e84](https://github.com/nicsuzor/academicOps/commit/e3e7e84b9b8497b6dd9d2cba4634c6e42a0d9c0b))
- **ida:** guard the premise-check gate against arming on spawns and wakes ([0083e4e](https://github.com/nicsuzor/academicOps/commit/0083e4e0a5ef42ea5d6891119da372dee6b4d091))

## [1.0.0](https://github.com/nicsuzor/academicOps/compare/v1.0.0...v1.0.0) (2026-11-03)

### Features

- **argument-map:** render argument maps from Argdown source through skill and general tools ([bbe50a2](https://github.com/nicsuzor/academicOps/commit/bbe50a22fda9a9ec113d806c81dd157badd10e54))
- **axioms:** clarify decision-request standard across axioms and downstream instructions ([c514498](https://github.com/nicsuzor/academicOps/commit/c514498e49a3b9025f3019648594ed09f09f82ef))
- **axioms:** clarify exercise-authority axiom to prevent over-engineered builds ([5b5e834](https://github.com/nicsuzor/academicOps/commit/5b5e8344a86100b048f89360143530a349c205fc))
- **checker:** apply single rule for when a checker reads a source ([445096d](https://github.com/nicsuzor/academicOps/commit/445096d920517aab06e3edba386c120518fa22d2))
- **ci:** retarget stray PRs to dev and lock main to release pipeline only ([890e3eb](https://github.com/nicsuzor/academicOps/commit/890e3ebce89a6bb4c523caec70aa6508ab7d8d0a))
- **ci:** retarget stray PRs to dev and lock main to release pipeline only ([57e1df8](https://github.com/nicsuzor/academicOps/commit/57e1df826a838be68afd22b4a466dd4157c80a04))
- **craft:** update instruction standards for personas, budgets, and density ([a7c550e](https://github.com/nicsuzor/academicOps/commit/a7c550e793b0a0c28437082b0f63aded00a1714c))
- **daily:** add daily note enrichment, verbatim request elevation, and dense prompt trawling workflows ([dc297e8](https://github.com/nicsuzor/academicOps/commit/dc297e86a4a5d96056467c801e3518bb58fb36e9))
- **daily:** add daily note enrichment, verbatim request elevation, and dense prompt trawling workflows ([191e7fd](https://github.com/nicsuzor/academicOps/commit/191e7fd504a76ad456676569c4db91d23077815b))
- **daily:** implement mobile capture triage in daily run and update enforcement map ([0cb59e9](https://github.com/nicsuzor/academicOps/commit/0cb59e903cb9fd30000ca68aa6f3cf4bba3c5829))
- **enforcement:** build class-spec review, runtime composition, and enforcement map discipline ([33118b8](https://github.com/nicsuzor/academicOps/commit/33118b820237e3ccaf528535b31f6623aa1cc4bd))
- **enforcement:** build class-standard check into Marsha's review instructions ([4992d10](https://github.com/nicsuzor/academicOps/commit/4992d10b3fcf1b83b5324643b6203cf11a317a6d))
- **enforcement:** design reviewer class-standard verification across changed files ([8c373dc](https://github.com/nicsuzor/academicOps/commit/8c373dcbb64a93bc897ab51de0670030b49ede3f))
- **enforcement:** design reviewer class-standard verification across changed files ([f9b7cf2](https://github.com/nicsuzor/academicOps/commit/f9b7cf2c2da24750dcca3ec813aafe3f889d37ef))
- **enforcement:** enforce brief satisfiability and reachable report demands ([73b1e8c](https://github.com/nicsuzor/academicOps/commit/73b1e8c046f38e73ab7672eae2050874c8684100))
- **enforcement:** implement decision steps on design research and follow-up structural placement ([8e0382a](https://github.com/nicsuzor/academicOps/commit/8e0382a0f3d1aefe78beff0602b60479c10dc9e8))
- **enforcement:** implement framework fix to prevent over-engineered builds ([a058c06](https://github.com/nicsuzor/academicOps/commit/a058c060d5d0696bfe58b30127ffa7c5b7bbc7d4))
- **enforcement:** implement human readability first universal axiom ([d972d3b](https://github.com/nicsuzor/academicOps/commit/d972d3bbf4735ad78df1835e04f7f6917be300a9))
- **enforcement:** implement premise-check handback format with inline citations ([80c4f89](https://github.com/nicsuzor/academicOps/commit/80c4f8988302f977b2e29b6e169617832c0d3e7d))
- **enforcement:** implement premise-check handback format with inline citations ([ad9322b](https://github.com/nicsuzor/academicOps/commit/ad9322baf0e7202b958d1d42edad38504dea90a2))
- **enforcement:** implement release-as-done lifecycle across instructions, dispatch, and reconcile ([a430d3d](https://github.com/nicsuzor/academicOps/commit/a430d3d9ee88c6a04000046b93dd3c5a08699617))
- **enforcement:** implement the four rule-handling and escalation fixes ([fa2157a](https://github.com/nicsuzor/academicOps/commit/fa2157a385f8462ab26bfb76c61b899f53e6f0c9))
- **hooks:** launch hooks via uv run python and bundle pyproject.toml ([c6c7a32](https://github.com/nicsuzor/academicOps/commit/c6c7a32f2f132d58bbc46775338d0c224e1bd70b))
- **hooks:** launch hooks via uv run python and bundle pyproject.toml ([d49245e](https://github.com/nicsuzor/academicOps/commit/d49245e08d14c755cbc227af0787abc8c97cbeff))
- **ida-telegram:** add accept and decline recommendation buttons to Telegram replies ([1ecb82a](https://github.com/nicsuzor/academicOps/commit/1ecb82ad6b05e6d93d5dd5d9e3ab401c19ec0e52))
- **ida-telegram:** add accept and decline recommendation buttons to Telegram replies ([c9f9085](https://github.com/nicsuzor/academicOps/commit/c9f90852b36ecd1009487e90bdad57163de305e3))
- **ida-telegram:** add Reasons button and multi-level argument chain response ([d2e4bba](https://github.com/nicsuzor/academicOps/commit/d2e4bbaf07e33517b8a02fc72f5b80d21e3a842b))
- **ida-telegram:** add Reasons button and multi-level argument chain response ([829d9b3](https://github.com/nicsuzor/academicOps/commit/829d9b3d3c02f8873ee0104fe5b868a90bb0b350))
- **ida-telegram:** add refresh-questions skill in telegram plugin ([c988028](https://github.com/nicsuzor/academicOps/commit/c988028eeb586c38ac1882822fd325c55b70c454))
- **ida-telegram:** add refresh-questions skill in telegram plugin ([#3201](https://github.com/nicsuzor/academicOps/issues/3201)) ([7fee84c](https://github.com/nicsuzor/academicOps/commit/7fee84ccdd3c222e0daa5f88d5f8028aec1bb006))
- **ida-telegram:** add rename_thread tool for Telegram forum topics ([0d3a494](https://github.com/nicsuzor/academicOps/commit/0d3a494986c7a54552182e8e7774be196639287a))
- **ida-telegram:** build menu-proposal skill and dynamic command synchronization ([d419740](https://github.com/nicsuzor/academicOps/commit/d419740569f21dd489e87dc3f849e606772e140b))
- **ida-telegram:** customisable reply button layout and consolidated predefined row ([c54566d](https://github.com/nicsuzor/academicOps/commit/c54566db71f85ad286a0b2da357cbead14696f5b))
- **ida-telegram:** dynamically build single shared command menu from installed skills ([df850ef](https://github.com/nicsuzor/academicOps/commit/df850ef2cc0ff39eabebc88164e36ebd97daa385))
- **ida-telegram:** dynamically build single shared command menu from installed skills ([e1f03ad](https://github.com/nicsuzor/academicOps/commit/e1f03ad9f491c84c80facd0afa5045f1e4f591b2))
- **ida-telegram:** implement Telegram-authoritative reaction handling and shared legend ([1d7ee2b](https://github.com/nicsuzor/academicOps/commit/1d7ee2bc89e4c72394a896ffe0d8934b09f11a8c))
- **ida-telegram:** implement Telegram-authoritative reaction handling and shared legend ([08cd9c7](https://github.com/nicsuzor/academicOps/commit/08cd9c77bf9382fd45d4c4273147476d1f7b5214))
- **ida-telegram:** normalize hyphenated commands and enforce interactive session boundaries ([4abf6b6](https://github.com/nicsuzor/academicOps/commit/4abf6b60578d403a3dd9782dfff62b187bda832b))
- **ida-telegram:** specify Telegram menu proposal workflow and add menu-proposal skill ([a6cd383](https://github.com/nicsuzor/academicOps/commit/a6cd383720b8f864354e92488725efb42501d263))
- **ida-telegram:** update Prime and Strategic command menus and add /daily ([37aba54](https://github.com/nicsuzor/academicOps/commit/37aba54aaeda4165ab6f503b155b69f923bd48bc))
- **ida:learn:** sharpen root-cause framework failure and active-voice rules ([d8d584c](https://github.com/nicsuzor/academicOps/commit/d8d584c39d57c1fc574a434a3f2f015379439bca))
- **ida:workflow-library:** add wf-refresh-questions template ([c237cbe](https://github.com/nicsuzor/academicOps/commit/c237cbe0a426f87f12569f7a66385ba59fc88511))
- **ida:** add dispatch-queue workflow -- ranked ready list, user choice, dispatch via the dispatcher ([26a7da2](https://github.com/nicsuzor/academicOps/commit/26a7da2f121089ad199ed9fa6f995ff322670aee))
- **ida:** add plan view generation and redrawing step to decompose skill ([c15b8ed](https://github.com/nicsuzor/academicOps/commit/c15b8edff0bcaf42769e1bc075e3b70791561d62))
- **ida:** bind task creation to user authority and route faults to learn ([fbb82ad](https://github.com/nicsuzor/academicOps/commit/fbb82adc038d2a2ff560305a54db646689523305))
- **ida:** dispatch-queue workflow -- Pauli finds ready tasks, Ida shows a ranked list, Sara dispatches ([a13e457](https://github.com/nicsuzor/academicOps/commit/a13e457cc5b9e1762fcb8ee671c28a486ed09153))
- **ida:** draw the planning skills by object and give them to Pauli ([f38cdf7](https://github.com/nicsuzor/academicOps/commit/f38cdf72a0b4bc02f1877269c8b1644b116064c4))
- **ida:** draw the planning skills by object and give them to Pauli ([50ca77d](https://github.com/nicsuzor/academicOps/commit/50ca77d38775aede18d4b07f411bfd19a0ce5195))
- **ida:** integrate review feedback on agent personas, unified verdicts, and review boundaries ([bddd0ee](https://github.com/nicsuzor/academicOps/commit/bddd0eefed9e609c81a69dd852fc1a34c0b46903))
- **ida:** make user task reports authoritative over task state in pauli ([e4ded37](https://github.com/nicsuzor/academicOps/commit/e4ded37143a8aeedb659ef4b9f2ac0b77451e123))
- **ida:** make user task reports authoritative over task state in pauli ([24ab647](https://github.com/nicsuzor/academicOps/commit/24ab64709ae31df9b37e00224d1a6d6b7581b4c5))
- **ida:** refine dialectical review roles, supervisor proportionality, and Pauli PKB guidance ([d172260](https://github.com/nicsuzor/academicOps/commit/d17226017f399544e5362b89218217f8e034eb29))
- **ida:** refine dialectical review roles, supervisor proportionality, and Pauli PKB guidance ([6630f4f](https://github.com/nicsuzor/academicOps/commit/6630f4f095c1026813681ff481dc5f94754b25f0))
- **ida:** replace argdown cli pre-sanitisation with tolerant native parser ([e230099](https://github.com/nicsuzor/academicOps/commit/e230099775d1799359eb010c599dd0c8df545a31))
- **ida:** report exact defects and actionable remediation on argdown block refusals ([de73ae8](https://github.com/nicsuzor/academicOps/commit/de73ae8061536336a2aa81b9a5eb467f738726e2))
- **ida:** report exact defects and remediation guidance on argdown refusals ([15f0d47](https://github.com/nicsuzor/academicOps/commit/15f0d479147c21b19b70f086d788d8cb158e3241))
- **ida:** revise dump skill for routine end-of-session wrap-up and synchronized graph handovers ([d0c14b8](https://github.com/nicsuzor/academicOps/commit/d0c14b8e04ca4b0dcd09bc204ccc77ca18c833de))
- **ida:** revise dump skill for routine end-of-session wrapup and update enforcement map ([6e18568](https://github.com/nicsuzor/academicOps/commit/6e185685a0797e8db894389a38f41004ad594472))
- **ida:** strike baseless doubts and find out by doing ([664756f](https://github.com/nicsuzor/academicOps/commit/664756f89495e8fb84bd47416b30d39da912c43b))
- **ida:** strike baseless doubts and find out by doing ([9b2719e](https://github.com/nicsuzor/academicOps/commit/9b2719e4465a7d16f94b2e2b7516cc81b0927770))
- **instructions:** carry out direct user instructions without merit re-ruling ([93a68ae](https://github.com/nicsuzor/academicOps/commit/93a68aed1eddc97be320e667acea4a54bcad1952))
- **instructions:** carry out direct user instructions without merit re-ruling ([a7c847c](https://github.com/nicsuzor/academicOps/commit/a7c847c589f7e6e92e777581ec657bf65288943d))
- **instructions:** retire polecat socket push and enforce non-PR QA child rule ([52bcbe3](https://github.com/nicsuzor/academicOps/commit/52bcbe3d9ade93f8f2c901962e71993af7fe6a95))
- **instructions:** retire polecat socket push and enforce non-PR QA child rule ([3b04da6](https://github.com/nicsuzor/academicOps/commit/3b04da620555b0e5172dce509bf7646724c19a78))
- **learn:** summarise evidence into bump comments on existing issues ([2a8b22e](https://github.com/nicsuzor/academicOps/commit/2a8b22e755fd48bc7558c8226c78887518fad717))
- **learn:** summarise evidence into bump comments on existing issues ([f2492b8](https://github.com/nicsuzor/academicOps/commit/f2492b82df1c091d552d52a622e0daa02b2d096d))
- **learn:** treat login and authentication failures as configuration failures ([#3393](https://github.com/nicsuzor/academicOps/issues/3393)) ([e147947](https://github.com/nicsuzor/academicOps/commit/e14794763c1e3e484238941f7026e444e6d1aa89))
- **new-project:** add markdownlint-cli2 configuration and rules to project stubs ([1b4f17a](https://github.com/nicsuzor/academicOps/commit/1b4f17a5de7734036ac6c6051a7ec178f7cbc1a5))
- **new-project:** add markdownlint-cli2 configuration and rules to project stubs ([33a0483](https://github.com/nicsuzor/academicOps/commit/33a0483310111524d806d1f169e6c41f364c5af0))
- **observability:** align session ID and conversation ID terminology and hook resolution ([cc35d65](https://github.com/nicsuzor/academicOps/commit/cc35d6501b1d4cdc5eda823892262f1a97ef4ef5))
- **observability:** align session ID and conversation ID terminology and hook resolution ([d8aabd4](https://github.com/nicsuzor/academicOps/commit/d8aabd4d58728741a735f118049b5536d2c8f801))
- **observability:** eliminate duplicate hook.raw_payload from aops-debug spans ([41eb4de](https://github.com/nicsuzor/academicOps/commit/41eb4de6015431285cb9d47ea7f79af4ec8f6e8c))
- **observability:** link subagents and hand-backs into one Phoenix session ([775cc57](https://github.com/nicsuzor/academicOps/commit/775cc579255eccbda9c75ddf3017d9e4bd49064e))
- **observability:** link subagents and hand-backs into one Phoenix session ([7d05c65](https://github.com/nicsuzor/academicOps/commit/7d05c6563344be752a4078da9fc293de198ce31c))
- **observability:** link subagents and hand-backs into one Phoenix session ([#3301](https://github.com/nicsuzor/academicOps/issues/3301)) ([623f06e](https://github.com/nicsuzor/academicOps/commit/623f06e4450d395e49a509b5c3744c2f2d9bba64))
- **observability:** strip hook payload content from debug OTel spans ([a5688d2](https://github.com/nicsuzor/academicOps/commit/a5688d25f3f83f48bd6982bed00567a50205fa1b))
- **observability:** strip hook payload content from debug OTel spans ([78cf146](https://github.com/nicsuzor/academicOps/commit/78cf146aa307693ad980df34e38b0a970906bb2e))
- **premise-check:** add fidelity procedure and departures pairing for specified constructs ([b50ec96](https://github.com/nicsuzor/academicOps/commit/b50ec96bfea805fc7a3c01d265359d5c2887507f))
- **premise-check:** add fidelity procedure and departures pairing for specified constructs ([378fc3d](https://github.com/nicsuzor/academicOps/commit/378fc3d3f9da6bdae4017dcbff23db477cf2df00))
- **premise-check:** add fidelity procedure and departures pairing for specified constructs ([1928aeb](https://github.com/nicsuzor/academicOps/commit/1928aeb786326cd5b7e69802689ddfd02e620bd6))
- **rbg:** implement single source of truth for user-scoped rules via COPE_USER_RULES_DIR ([b1560f7](https://github.com/nicsuzor/academicOps/commit/b1560f70e89f56b9ec07d3bdd5db9b40482679c6)), closes [#3133](https://github.com/nicsuzor/academicOps/issues/3133) [#3134](https://github.com/nicsuzor/academicOps/issues/3134)
- **reify:** build outcome-oriented task contracts and full-context file inspection ([3fe6361](https://github.com/nicsuzor/academicOps/commit/3fe6361effed00b7ee44d14e3859d0a9c1e35cdb)), closes [#3157](https://github.com/nicsuzor/academicOps/issues/3157)
- **reify:** outcome-oriented task reification and full-context file inspection ([eb42a43](https://github.com/nicsuzor/academicOps/commit/eb42a439322416896a701ac17a7c317daa250992))
- **review:** match standards to artifact genre, gate primary-material audits by risk, and enforce warrant/authority checks ([8964f33](https://github.com/nicsuzor/academicOps/commit/8964f332afa271fab56f6f9844c77305b3445c58))
- **review:** refine review lane boundaries, Gate 0 early stopping, and PKB batch projection ([bcac7bc](https://github.com/nicsuzor/academicOps/commit/bcac7bc6c0524e2803ed0247a8e2dbcef0cc457b))
- **review:** refine review lane boundaries, Gate 0 early stopping, and PKB batch projection ([4cb97c5](https://github.com/nicsuzor/academicOps/commit/4cb97c524357c98569346413e30429e4152b1617))
- **rules:** carry framework-failure root cause and delivery-based dropped rule into instructions ([5d068d6](https://github.com/nicsuzor/academicOps/commit/5d068d640c05453b58e15c7fcdae8f898ed4de4f))
- **rules:** carry framework-failure root cause and delivery-based dropped rule into instructions ([d0e1bcb](https://github.com/nicsuzor/academicOps/commit/d0e1bcbe8ddd302604755fb3929aeea777c26bb5))
- **rules:** implement current-state-only project-local rules ([e4368f9](https://github.com/nicsuzor/academicOps/commit/e4368f991a5a97a65d0fe8d2e0fbb7df5b7fdb65))
- **session-trace:** link each transcript turn to its Phoenix span and session ([5303644](https://github.com/nicsuzor/academicOps/commit/5303644338758fc955485989c08d775659cc813f))
- **session-trace:** link each transcript turn to its Phoenix span and session ([8c26810](https://github.com/nicsuzor/academicOps/commit/8c268102c1167e96e6214981e1f0adacb3df37af))
- **session-trace:** unify transcript durability and multi-harness instructions ([94d7e5a](https://github.com/nicsuzor/academicOps/commit/94d7e5a2b3573fd3ab63c4c98b687089dd15de90))
- **session-trace:** unify transcript durability and multi-harness instructions ([846ca54](https://github.com/nicsuzor/academicOps/commit/846ca54dab0fd9d18021fe11007873b0d65c9545))
- **skills:** tighten logical sufficiency, inference bars, and durable PKB deliverables ([836d05f](https://github.com/nicsuzor/academicOps/commit/836d05f70c433b35732387a028d32b11573452f9))
- **skills:** tighten logical sufficiency, inference bars, and durable PKB deliverables ([66f5848](https://github.com/nicsuzor/academicOps/commit/66f58485a6bdb2f1450877e31995da0e351c5b5a))
- **specs:** specify authoritative user task reports in pauli ([69b4516](https://github.com/nicsuzor/academicOps/commit/69b4516281517b2183fc909fe0086de192018efb))
- **telegram:** cut Mini App over to Overwhelm Dashboard and retire standalone static serving ([76146a3](https://github.com/nicsuzor/academicOps/commit/76146a3474650e326354ed6666119bf9bd908016))
- **telegram:** cut Mini App over to Overwhelm Dashboard and retire standalone static serving ([ba4c1ff](https://github.com/nicsuzor/academicOps/commit/ba4c1ff07ebef98ab045ec84092ff7aca379c9d5))
- **telemetry:** extract tool.summary span attribute and require toolSummary on portal codemode calls ([9890ba0](https://github.com/nicsuzor/academicOps/commit/9890ba002e034d0fb79270a4664b15ece4910e94))
- **telemetry:** extract tool.summary span attribute and require toolSummary on portal codemode calls ([22dace1](https://github.com/nicsuzor/academicOps/commit/22dace1de8362db813f7c6341d65d88d41b750f1))
- **testing:** enforce outputs-not-contents in testing rule, TDD workflow, and enforcement map ([807269f](https://github.com/nicsuzor/academicOps/commit/807269f3b41ca838d30c6c84e4e8d4ed4cbb22e6))
- **workflows:** add project-local and universal PR move-along and sweep workflows ([6f8a943](https://github.com/nicsuzor/academicOps/commit/6f8a943727fc004c83035449025021e919a600c2))
- **workflows:** design daily-run mobile capture triage in capture-intake spec ([f915084](https://github.com/nicsuzor/academicOps/commit/f91508441c6741f546cd047797582b3cbec2cbac))
- **workflows:** design daily-run mobile capture triage in capture-intake spec ([1496794](https://github.com/nicsuzor/academicOps/commit/14967943819737f8a8a0b570b15bbdf554669700))
- **workflows:** enforce proportionate review before pull request approval ([aacc931](https://github.com/nicsuzor/academicOps/commit/aacc931cb489403fd95a45f238728981715647d9))
- **workflows:** implement dialectical review template and retire wf-review ([5adc4d6](https://github.com/nicsuzor/academicOps/commit/5adc4d6d87cd03183f4029107fb7b3bf8c422681))
- **workflows:** make PR creation instructions modular and focus descriptions on approach ([b08a6d9](https://github.com/nicsuzor/academicOps/commit/b08a6d98ed620e7c91693194ce1736c82efbc198))
- **workflows:** make PRs require only green checks and review before approval ([f3e34f8](https://github.com/nicsuzor/academicOps/commit/f3e34f88a2787d0ac6fdd7a00f5574c2615ef28a))
- **workflows:** make PRs require only green checks and review before approval ([59f6d9f](https://github.com/nicsuzor/academicOps/commit/59f6d9fbc87ef6cd66f48d61d35012f9ba518c20))
- **workflows:** mark draft PRs ready for review on code step completion ([bdd21ea](https://github.com/nicsuzor/academicOps/commit/bdd21ea99dd4a465444aaa44fdf99e03f165c870))
- **workflows:** mark draft PRs ready for review on code step completion ([0844744](https://github.com/nicsuzor/academicOps/commit/0844744ab17c487f265b7b3cbe8359aef39abbbd))
- **workflows:** modularize e2e certification and emphasize live trace evaluation ([a1bee25](https://github.com/nicsuzor/academicOps/commit/a1bee25918f6ba21b9969772dfe870400d27ae36))
- **workflows:** specify dialectical review as default review workflow ([76c972c](https://github.com/nicsuzor/academicOps/commit/76c972c538b428e6c6c7db27e6d24e875f336938))
- **workflows:** specify dialectical review as default review workflow ([efccfa8](https://github.com/nicsuzor/academicOps/commit/efccfa8f52b419859c9b6d4506644b3ef483debe))
- **workflows:** support single-worker parallel fan-out mode in PR sweep and move-along workflows ([e318a55](https://github.com/nicsuzor/academicOps/commit/e318a55037ec93fc64de0e1c9d19fe25c912d365))
- **workflows:** unify spec-then-build lifecycle on one draft-then-ready PR ([bd25f01](https://github.com/nicsuzor/academicOps/commit/bd25f01427ece53820a019784eb573b49d861b03))
- **workflows:** unify spec-then-build lifecycle on one draft-then-ready PR ([141d5fa](https://github.com/nicsuzor/academicOps/commit/141d5faae62fd0f2eee52ee7edc15100f88c89b1))

### Bug Fixes

- **daily:** make PKB tpl_daily the only daily note template ([6eed20d](https://github.com/nicsuzor/academicOps/commit/6eed20d1fafc0f52727b0ce987e6cfd2c6187ca0))
- **daily:** remove daily skill in favor of PKB template ([5ba2ea3](https://github.com/nicsuzor/academicOps/commit/5ba2ea334a0926a0579b97b6c7965d20817bc248))
- **daily:** stop daily workflow from reading traces or trace store ([4d61f5a](https://github.com/nicsuzor/academicOps/commit/4d61f5a75a6bff523a74fe6df1459a82d778f7b8))
- **daily:** update daily note workflow and template per approved design ([e9cca28](https://github.com/nicsuzor/academicOps/commit/e9cca288c15f94a0ecf307240ad4d63e13b8c5cf))
- **enforcement:** correct relative link to governing spec and tighten positive phrasing ([bfbbbb0](https://github.com/nicsuzor/academicOps/commit/bfbbbb04ea449cf77c3b3c60c0c56786fee849fc))
- **enforcement:** hotfix enforcement map into concise rule-to-enforcement-kind cross-reference table ([f8bc57e](https://github.com/nicsuzor/academicOps/commit/f8bc57e95734c3528954229bfb3d304773c440a7))
- **fault-reporting:** disable mechanical hook and move fault reporting to CORE.md ([0c4ca16](https://github.com/nicsuzor/academicOps/commit/0c4ca16bd0890727676cd6ecf73b0f07ea311bb6))
- **hooks:** enable agy SessionStart hook and render startup systemMessage ([9f0947b](https://github.com/nicsuzor/academicOps/commit/9f0947b60aef88d0b8248c902516080a4963c439))
- **hooks:** enable agy SessionStart hook and render startup systemMessage ([3e12ecf](https://github.com/nicsuzor/academicOps/commit/3e12ecf746ab9b910503624ed7f1e5ae9e508fcd))
- **hooks:** narrow relation target types before adding to connected statements ([7be80df](https://github.com/nicsuzor/academicOps/commit/7be80dfad3b812c6e7c03af6fa3a35d752c26fb1))
- **hooks:** record premise verdicts on task-record handbacks and enforce consistency ([ca46c48](https://github.com/nicsuzor/academicOps/commit/ca46c482c1ff5229dab4472a1a011751b4cab846))
- **hooks:** record premise verdicts on task-record handbacks and enforce consistency ([56765ff](https://github.com/nicsuzor/academicOps/commit/56765ff958f32022784ec3439194eb1b46ec319e))
- **hooks:** separate SubagentStart honesty from PostToolBatch and UserPromptSubmit hearsay ([fc676ea](https://github.com/nicsuzor/academicOps/commit/fc676ea3d386d64e5cc9fd6a638e9ae259c67933))
- **hooks:** separate SubagentStart honesty from PostToolBatch and UserPromptSubmit hearsay ([87cd59e](https://github.com/nicsuzor/academicOps/commit/87cd59ed9530855d8adab932c6a54b412dbd2049))
- **hooks:** use uv run python in hearsay_gate and phoenix_transcript ([374e586](https://github.com/nicsuzor/academicOps/commit/374e586c2d2a5a04ad886cfb095c2d019c22c3bb))
- **hydration:** authenticate crew/local sessions and handle AGY session-start hooks ([#3218](https://github.com/nicsuzor/academicOps/issues/3218)) ([18f3fdc](https://github.com/nicsuzor/academicOps/commit/18f3fdcdf3c5ad7c0b8c4b86d5ff2bd7db91bb8d))
- **hydration:** pass snippet detail and limit 5 to eliminate prompt truncation ([115783a](https://github.com/nicsuzor/academicOps/commit/115783a4a1e27beeb88785cdebe041d09958c7da))
- **hydration:** pass snippet detail and limit 5 to eliminate prompt truncation ([448aaa1](https://github.com/nicsuzor/academicOps/commit/448aaa11fd1db8348d05f12f774cceabca5756dc))
- **hydration:** skip AGY session-start hooks and handle session expiry ([#3218](https://github.com/nicsuzor/academicOps/issues/3218)) ([c6d5800](https://github.com/nicsuzor/academicOps/commit/c6d58001a4245b63d0bb8a20851059535f5b9d7b))
- **ida-telegram:** acknowledge taps on caller-supplied reply buttons immediately ([625c5e7](https://github.com/nicsuzor/academicOps/commit/625c5e7f9d49c435fdfc2fbb4186306c6a48ad71)), closes [#3339](https://github.com/nicsuzor/academicOps/issues/3339) [#3340](https://github.com/nicsuzor/academicOps/issues/3340)
- **ida-telegram:** allow multi-request sessions and enforce issuer check in Cloudflare Access JWT verification ([d355e53](https://github.com/nicsuzor/academicOps/commit/d355e53e7efc421edc868b0ec74c95b20d70dfd2))
- **ida-telegram:** allow multi-request sessions and enforce issuer check in Cloudflare Access JWT verification ([783485d](https://github.com/nicsuzor/academicOps/commit/783485d15532f4d9c4bfaedb97abe2ab01b34a9a))
- **ida-telegram:** default to threaded conversations in forum topics ([bd0d428](https://github.com/nicsuzor/academicOps/commit/bd0d428c5b4f9066fb4a13bcb0e2a83e8652c773))
- **ida-telegram:** default to threaded conversations in forum topics ([2bd094a](https://github.com/nicsuzor/academicOps/commit/2bd094a1470dd6f0988a737b197399bb0b4a29ee))
- **ida-telegram:** detect and surface failed question deliveries ([#3415](https://github.com/nicsuzor/academicOps/issues/3415)) ([5e575e1](https://github.com/nicsuzor/academicOps/commit/5e575e122c2e571b4e156741197a3817a7464e14))
- **ida-telegram:** detect and surface failed question deliveries ([#3415](https://github.com/nicsuzor/academicOps/issues/3415)) ([2dc330e](https://github.com/nicsuzor/academicOps/commit/2dc330e39ef0930fbc1e076ca48321d11f795a8c)), closes [#3414](https://github.com/nicsuzor/academicOps/issues/3414)
- **ida-telegram:** fail fast on bridge socket parse errors, scrub private domain, and update spec ([e8ab188](https://github.com/nicsuzor/academicOps/commit/e8ab1880c5ce9c2310cbe39dbb109d038d7a9213))
- **ida-telegram:** guarantee question card delivery with buttons over Telegram ([e156744](https://github.com/nicsuzor/academicOps/commit/e1567446812147d1fb3456c4a0d8ee5e35c52bf9))
- **ida-telegram:** guarantee question card delivery with buttons over Telegram ([a7a6f53](https://github.com/nicsuzor/academicOps/commit/a7a6f538c8d8a8bb9eb53bc790dc7ac75eb05f82)), closes [#3414](https://github.com/nicsuzor/academicOps/issues/3414)
- **ida-telegram:** halt on hook infrastructure errors and signal MCP tool failure ([6705044](https://github.com/nicsuzor/academicOps/commit/6705044d7c17f3c745ea8f312cdd6a1ef342b10c))
- **ida-telegram:** remediate review findings on unified command menu ([955317c](https://github.com/nicsuzor/academicOps/commit/955317c30c145f89e61f028ea3c7ed62e66d16c8))
- **ida-telegram:** replace invalid cat reaction with whale for polecat dispatch ([#3402](https://github.com/nicsuzor/academicOps/issues/3402)) ([0ffdcad](https://github.com/nicsuzor/academicOps/commit/0ffdcad38ab844882d1318f932bb13b11752d518))
- **ida-telegram:** resolve voice command candidate search for speak.sh and transcribe.sh ([016376a](https://github.com/nicsuzor/academicOps/commit/016376a007e7998eb625236477e37b97271baed8))
- **ida-telegram:** verify Cloudflare Access JWT assertions on web API ([a0c1966](https://github.com/nicsuzor/academicOps/commit/a0c1966bcd85d56edc80376fbdc4be7c5ea00a05))
- **ida-telegram:** verify Cloudflare Access JWT assertions on web API ([966b7b8](https://github.com/nicsuzor/academicOps/commit/966b7b8dd484133a93ba834a4f491db5273db555)), closes [#3119](https://github.com/nicsuzor/academicOps/issues/3119)
- **ida:** address review remediations for MCP caller session injection ([d05c226](https://github.com/nicsuzor/academicOps/commit/d05c226d15fdc90a5ea4bc3fe1079cb9d1ded9bf))
- **ida:** adopt gender-neutral phrasing in planning skills and specs ([510f1f0](https://github.com/nicsuzor/academicOps/commit/510f1f07ca17480b2e2d9d1fb4fe8c92bce2e4a5))
- **ida:** adopt gender-neutral phrasing in planning skills and specs ([0022f05](https://github.com/nicsuzor/academicOps/commit/0022f05bd9e2560006e4a58e7775e8a7bbfb2d12))
- **ida:** inject _session only into MCP servers that consume it ([8e8db70](https://github.com/nicsuzor/academicOps/commit/8e8db701f339e305dd522468ceb12d43fe4f4deb))
- **ida:** inject _session only into MCP servers that consume it ([846e371](https://github.com/nicsuzor/academicOps/commit/846e371e4cddbee9f36d88a5e9b4d2e2c3b6896f))
- **ida:** premise-check reminders call its form a restricted subset of Argdown, not 'not public Argdown' (hotfix, [#3228](https://github.com/nicsuzor/academicOps/issues/3228)) ([#3410](https://github.com/nicsuzor/academicOps/issues/3410)) ([230ba55](https://github.com/nicsuzor/academicOps/commit/230ba5545c6a21c8cdfb70954e8b35dc05accd24))
- **ida:** remediate PR [#3156](https://github.com/nicsuzor/academicOps/issues/3156) review comments and unify argdown format (aops_ac6c4b14) ([f8848b6](https://github.com/nicsuzor/academicOps/commit/f8848b684f7a2dbc230ecb97981c075f5b80c8ab))
- **ida:** reminders tell agents to load premise-check before writing or checking ([#3228](https://github.com/nicsuzor/academicOps/issues/3228)) ([#3409](https://github.com/nicsuzor/academicOps/issues/3409)) ([a77a54d](https://github.com/nicsuzor/academicOps/commit/a77a54db0588962cb6681f13d5a937d4adc66bbd))
- **ida:** strengthen evidence contract boundaries and fix hearsay and verdict parser defects at source (aops_4db4eb3d) ([0e0eaee](https://github.com/nicsuzor/academicOps/commit/0e0eaeecf53a69ff3caee1f552018a08b741f566))
- **ida:** support glued result closing fences and unwrap task notifications ([99473bb](https://github.com/nicsuzor/academicOps/commit/99473bbda30344a681dffaee36ff732cf973fe7a))
- **ida:** support glued result closing fences and unwrap task notifications ([77f4a47](https://github.com/nicsuzor/academicOps/commit/77f4a475cea64dd6a8b6fcb5208e0d78490c4f99))
- **ida:** support multiple inference line validation and parsing in premise check ([400c73e](https://github.com/nicsuzor/academicOps/commit/400c73e3ebffff87dae7ba733dac1d3543d1576d))
- **instructions:** strip external system implementation details from sara and dispatch ([aac1eb4](https://github.com/nicsuzor/academicOps/commit/aac1eb462da89b5feedf26873a3a94536be87161))
- **observability:** route /session-trace through MCP proxy & emit full aops-debug OTel traces ([f0d8669](https://github.com/nicsuzor/academicOps/commit/f0d86691b6f67418b2e08db9faa76388a76547e2))
- **observability:** route session-trace through MCP proxy and emit full aops-debug OTel traces ([42f451b](https://github.com/nicsuzor/academicOps/commit/42f451bdbd9a78e09855009d5e4efda3ea073b72))
- **premise-check:** dedent indented hand-backs and refuse unparsable blocks ([b288269](https://github.com/nicsuzor/academicOps/commit/b2882696faf611613b02fc5e47148f13dc978453))
- **premise-check:** dedent indented hand-backs and refuse unparsable blocks ([a9b2dd6](https://github.com/nicsuzor/academicOps/commit/a9b2dd62628280bd83fe3a8ec73dadb3323e247c))
- **premise-check:** handle indented premise continuation lines and scrub test comment ([3545009](https://github.com/nicsuzor/academicOps/commit/3545009dead464344d87acdfcd705a1a55132869))
- **premise-check:** support unified block shape, transport decoding, and named refusal defects ([#3401](https://github.com/nicsuzor/academicOps/issues/3401)) ([779b9f7](https://github.com/nicsuzor/academicOps/commit/779b9f703cb7179fa6bab667eaaa4cdab2315f76))
- **premise-check:** tolerate meaning-free whitespace in report argument readers ([169a43d](https://github.com/nicsuzor/academicOps/commit/169a43ddd3c37ca2b1d5b7e1bec547b7aaac2043))
- **premise-check:** tolerate meaning-free whitespace in report argument readers ([9fe3f20](https://github.com/nicsuzor/academicOps/commit/9fe3f20d0c1a165d2c61e332319ee0194b9e39c9))
- **rbg:** generate and verify axioms README index to prevent drift ([0a3a85b](https://github.com/nicsuzor/academicOps/commit/0a3a85b3e0a07a4dfa676fd882758602d4a7e8e7))
- **rbg:** generate and verify axioms README index to prevent drift ([bf934ca](https://github.com/nicsuzor/academicOps/commit/bf934ca104b5c80241e866aa4c438def97038b84)), closes [#3136](https://github.com/nicsuzor/academicOps/issues/3136)
- **reify:** excise inlined QA follow-up rules, Non-PR QA child rule, and invalid spec anchor ([2f1bb70](https://github.com/nicsuzor/academicOps/commit/2f1bb70b28bd63430e6158214394fe3b0ff3df7b))
- **reify:** restore task-writing requirements, Non-PR QA child rule, and pinpoints ([824322c](https://github.com/nicsuzor/academicOps/commit/824322c808a34b84ad46c5ce7c0bca1ef06f4bca))
- **reify:** restore worker-task-writing rules and align enforcement map pinpoints ([c71edeb](https://github.com/nicsuzor/academicOps/commit/c71edeba6ae9199665391066dcf5dee08212f960))
- **release:** authenticate publish to main under GITHUB_TOKEN integration and address review findings ([44af95b](https://github.com/nicsuzor/academicOps/commit/44af95b1e329af689b5c7568a39044b197585b16))
- **release:** carry stray main merges into release/v1.0-rc0 ([37676fe](https://github.com/nicsuzor/academicOps/commit/37676fe5352e98d046f09cb53bdca8338a58f9f7))
- **review:** make expert reviewer fail fail combined verdict ([#3217](https://github.com/nicsuzor/academicOps/issues/3217)) ([#3222](https://github.com/nicsuzor/academicOps/issues/3222)) ([e09cda9](https://github.com/nicsuzor/academicOps/commit/e09cda9a2049ee457b5c3263cde34af05d76e11e))
- **rules:** move daily dropped-rule changes to PKB tpl_daily ([58fbd73](https://github.com/nicsuzor/academicOps/commit/58fbd73b45d396f7f912204c44d04298bd6cf7e9))
- **rules:** replace mechanical index checks with general project rule to maintain indexes ([8fbeda5](https://github.com/nicsuzor/academicOps/commit/8fbeda535ad9316e9a035e5705446d8e4bf6e025))
- **session-trace:** correct stale Phoenix SQL recipes; add file-first cross-session search ([#3221](https://github.com/nicsuzor/academicOps/issues/3221)) ([c78ae0b](https://github.com/nicsuzor/academicOps/commit/c78ae0b0bd8a5d131286beb2890c1fe86f1d835b))
- **specs:** align enforcement map extract with inclusion filter ([f348314](https://github.com/nicsuzor/academicOps/commit/f34831460ada9714ea9c1848ba358991272962c9))
- **specs:** align enforcement map rows with map inclusion and concision spec ([53445f2](https://github.com/nicsuzor/academicOps/commit/53445f2e8ffb60f7924e1bbf15fa76deb5cf1637))
- **specs:** align enforcement map rows with map inclusion and concision spec ([45e785e](https://github.com/nicsuzor/academicOps/commit/45e785e9893ab135fa8b43e21bc3daed75f15332))
- **telegram:** remove backward-compatibility fallback routing and silent resolution defaults ([0eee68d](https://github.com/nicsuzor/academicOps/commit/0eee68d80c9e1e8558ca210d832dadb294b76a2c))
- **templates:** preserve specification approval requirement before implementation ([e3ecfc0](https://github.com/nicsuzor/academicOps/commit/e3ecfc056200c74a9d65e2b37d59cbc3bf63af47))
- **tests:** scrub internal tracking ID from test header comment ([4f1c856](https://github.com/nicsuzor/academicOps/commit/4f1c856714646bbb063d32cabdfaeb7d968d1d27))
- **tracer:** close hook tracer model call coverage gaps against native OTel ([323a085](https://github.com/nicsuzor/academicOps/commit/323a085285fa2018688dbe22c1cf5cb24fdf5f70))
- **tracer:** close hook tracer model call coverage gaps against native OTel ([86a9a8d](https://github.com/nicsuzor/academicOps/commit/86a9a8d7f8df6fc623697860aa3731ba3b2051c7))
- **tracer:** narrow transcript path type check in start_turn ([5cf8144](https://github.com/nicsuzor/academicOps/commit/5cf8144f0f9a8e27548a92f7a5517dee176201a6))
- **tracer:** stop turn roots repeating an earlier prompt on unprompted turns ([689b501](https://github.com/nicsuzor/academicOps/commit/689b501de48efbfd69814e5ddb80bb92d50e0585))
- **tracer:** stop turn roots repeating an earlier prompt on unprompted turns ([de02711](https://github.com/nicsuzor/academicOps/commit/de027119e44f06f8b3dbdf8e395ad0371f43dea2))
- **workflow-library:** route plans and designs to PKB in workflow templates ([135e85a](https://github.com/nicsuzor/academicOps/commit/135e85ac9035fc115cb22c3d65300ef7e8de5999))
- **workflow-library:** route plans and designs to PKB instead of repo markdown files ([f9eac36](https://github.com/nicsuzor/academicOps/commit/f9eac36a943bdb2dd8ccf44c1656eafec39fa922))
- **workflow:** remove worker review release instructions and update enforcement citation ([2e34042](https://github.com/nicsuzor/academicOps/commit/2e3404206a4d3819026c91ad551a602f19d12b68))
- **workflows:** configuration is not code that executes; it owes no test ([ffef475](https://github.com/nicsuzor/academicOps/commit/ffef47584537df05a75466bbdc0677b4e69d3cbd))
- **workflows:** configuration owes no test ([9c82f62](https://github.com/nicsuzor/academicOps/commit/9c82f626480b87296265246096f3c3b84f210bb0))
- **workflows:** restore canonical enforcement files from release/v1.0-rc0 ([c3e3c31](https://github.com/nicsuzor/academicOps/commit/c3e3c31790bbdb7949358f46dd6fef35bfb12aac))

### Code Refactoring

- **agents:** route to CORE.md through startup files only and clean agent definitions ([a44b99f](https://github.com/nicsuzor/academicOps/commit/a44b99fdacb32a4ae41e72a4357157dbc55e3ab2))
- **argument-map:** remove deprecation notes and delete deprecated scripts ([9581850](https://github.com/nicsuzor/academicOps/commit/958185028c47219c7c1d0bafee7d5bd749bb0983))
- **axioms:** delete content test and remove axiom cross-references ([7828639](https://github.com/nicsuzor/academicOps/commit/782863980cb00f75b360c84a79d43cac8733ecc3))
- **ida-telegram:** move question sweep to refresh-questions skill in telegram plugin ([0d4d1f2](https://github.com/nicsuzor/academicOps/commit/0d4d1f2db6ac426a1454e5a9d19c1d68ea79c5c2))
- **ida-telegram:** replace proposal engine with agent workflow and align spec ([a82ef1c](https://github.com/nicsuzor/academicOps/commit/a82ef1c3f9e5b1b3d7743c2f68fbdf6a1456c1b7))
- **ida:** remove PKB_MCP_HEADERS and standardize on canonical token pairs ([875a871](https://github.com/nicsuzor/academicOps/commit/875a871d91744c686e65ad98dea472dbca0e1ba1))
- **ida:** remove PKB_MCP_HEADERS and standardize on canonical token pairs ([a4d8fc4](https://github.com/nicsuzor/academicOps/commit/a4d8fc4dbc0ed2efb1bf94aa42d64e780393b552))
- **ida:** standardize prompt hydration on single canonical token pair ([9f42720](https://github.com/nicsuzor/academicOps/commit/9f4272075d7f2d2d4a4ef768d8bb68cbc68f2949))
- **instructions:** generalize over-specific rules and enforce craft quality gates ([14f55f9](https://github.com/nicsuzor/academicOps/commit/14f55f956142bd344ce709c86607f636367159c4))
- **instructions:** generalize over-specific rules and enforce craft quality gates ([c975ad8](https://github.com/nicsuzor/academicOps/commit/c975ad80a2a559e62cfd7c0465a527dd82c4af62))
- **pkb:** incorporate remaining skill and workflow cleanups from [#3177](https://github.com/nicsuzor/academicOps/issues/3177) ([2a7c4ff](https://github.com/nicsuzor/academicOps/commit/2a7c4ff20aaf387072c225dfc8c040a53e1a5556))
- **reify:** rewrite reify skill to compose modular workflows and clean enforcement map ([8288702](https://github.com/nicsuzor/academicOps/commit/8288702200de811027ce4037c887a81e75d97da3))
- **specs:** align capture-intake spec with spec genre standard ([54e3f74](https://github.com/nicsuzor/academicOps/commit/54e3f74e35caf2f1002e52cddb2e3970674037f2))
- **templates:** add directive that issues belong in comments not specs ([84edaad](https://github.com/nicsuzor/academicOps/commit/84edaadc2c3b18c90968638685b0f25f028dc4bb))
- **templates:** revise PR template for clarity and concision ([cecea63](https://github.com/nicsuzor/academicOps/commit/cecea6374dca575faf37611e5038e56f06e0750f))
- **templates:** revise PR template for clarity and concision ([e7f2416](https://github.com/nicsuzor/academicOps/commit/e7f24169a8c6d289525cb5dbf9f1622cd46ae845))
- **workflows:** abstract integration base branch to CORE.md and clean enforcement map ([1cb4193](https://github.com/nicsuzor/academicOps/commit/1cb41931f646a024854e6d64bce3d7b89791dd0a))
- **workflows:** place review process in workflow templates and strip from skills ([6a5559d](https://github.com/nicsuzor/academicOps/commit/6a5559d72c533d0b5a6e2964bbc4dce593e55cda))
- **workflows:** reframe sweep to parallel fan-out and decouple triage from execution ([86f644b](https://github.com/nicsuzor/academicOps/commit/86f644bf9affea054abb9d02b0c14bbf9312d554))
- **workflows:** remove enforcement map edits and strip workflow cross-references ([39e7251](https://github.com/nicsuzor/academicOps/commit/39e7251c3aec8bf5cd64a722ebfc6708eddbb400))
- **workflows:** simplify review requirement to proportionate selection in major workflows ([23c38e1](https://github.com/nicsuzor/academicOps/commit/23c38e1b554f2b3a81b4cad6902b94f9f53a1f20))
- **workflows:** streamline default review spec and update enforcement spec ([7f34b6b](https://github.com/nicsuzor/academicOps/commit/7f34b6b4c6ca162c282cd8e75724f0fdba3b63b0))

### Documentation

- **craft:** incorporate PR review feedback for references, descriptions, and intro ([53a0905](https://github.com/nicsuzor/academicOps/commit/53a09056b86350cfce07b7951c2bdf3da66e1601))
- **dump:** conform description to affirmative-first 75% budget and add contrastive redirect ([fce6002](https://github.com/nicsuzor/academicOps/commit/fce600226209f0bf90ad1df19097795883838490))
- **enforcement:** address review findings on handback format design ([f92d4f6](https://github.com/nicsuzor/academicOps/commit/f92d4f65ef2e1a0cd91527f1daa008bd4446266a))
- **enforcement:** align enforcement.md and ENFORCEMENT-MAP pinpoints with modular reify ([4359fe4](https://github.com/nicsuzor/academicOps/commit/4359fe48722993331445d9a5f699635c3c89bed1))
- **enforcement:** align spec and tests with writing and testing standards ([e040a3b](https://github.com/nicsuzor/academicOps/commit/e040a3b1fca02b193c0dd71f9cbffb44213f567e))
- **enforcement:** align with companion specs, scrub provenance, and refine invariants ([6256ca8](https://github.com/nicsuzor/academicOps/commit/6256ca8a7c72a20425de9f6be611430ebe6aed95))
- **enforcement:** cut double handback decision to decision and reason only ([18e92c5](https://github.com/nicsuzor/academicOps/commit/18e92c5e14d07d8a7fa04fab9580eb15c45fa21f))
- **enforcement:** design brief satisfiability and report demand boundaries ([88ea3bd](https://github.com/nicsuzor/academicOps/commit/88ea3bd1ffd31201c7183c1e98f2aa712cbd2455))
- **enforcement:** design brief satisfiability and report demand boundaries ([2bb3b64](https://github.com/nicsuzor/academicOps/commit/2bb3b64952790d0e5125ea7ea27c10065e4d4c79))
- **enforcement:** design class-spec review, runtime composition, and enforcement map discipline ([2f1f8e6](https://github.com/nicsuzor/academicOps/commit/2f1f8e697e1099fea4abeb59eeb5adfa1b1823dd))
- **enforcement:** design complete daily run step execution enforcement ([#3290](https://github.com/nicsuzor/academicOps/issues/3290)) ([a2f5891](https://github.com/nicsuzor/academicOps/commit/a2f58911ff52d6c86fec5928eaabd384682cd05a))
- **enforcement:** design decision steps on design research and follow-up placement ([5186077](https://github.com/nicsuzor/academicOps/commit/5186077e38c9a00a4f2aae805e9e09ba19734c2b))
- **enforcement:** design decision steps on design research and follow-up placement ([d0dbc1b](https://github.com/nicsuzor/academicOps/commit/d0dbc1bfc3a0863934efe68a7c082f5361248ce0))
- **enforcement:** design direct user instruction execution and authority boundary ([ca4b66d](https://github.com/nicsuzor/academicOps/commit/ca4b66d04f152d8fc159f05588bb2a09d41dafc5))
- **enforcement:** design framework-only enforcement line and removal inventory ([031acaa](https://github.com/nicsuzor/academicOps/commit/031acaabd8e5866b8c27041de6f2f556cb179d61))
- **enforcement:** design framework-only enforcement line and removal inventory ([10ff47d](https://github.com/nicsuzor/academicOps/commit/10ff47deeb8b7e45bd68b0b940ca4931d80c7a21))
- **enforcement:** design human readability first universal axiom ([1784478](https://github.com/nicsuzor/academicOps/commit/1784478b2e232d108b34479b284c1a2c70d39ddb))
- **enforcement:** design outcome-oriented task reification and full-context file inspection ([b3df8aa](https://github.com/nicsuzor/academicOps/commit/b3df8aae7b144adb97d1222bf82847753976704b)), closes [#3157](https://github.com/nicsuzor/academicOps/issues/3157)
- **enforcement:** design outputs-not-contents testing rule and workflow integration ([f5f676b](https://github.com/nicsuzor/academicOps/commit/f5f676bbc2806224c95be6ab4bcaf1accbb20316))
- **enforcement:** design outputs-not-contents testing rule and workflow integration ([ddfc88c](https://github.com/nicsuzor/academicOps/commit/ddfc88c2c4181f53f503af8c4755fdec4f28c8d5))
- **enforcement:** design release-as-done lifecycle and retirement of agent review status ([7404c29](https://github.com/nicsuzor/academicOps/commit/7404c297dcdea28253874f6480fefec553dabb3b))
- **enforcement:** design release-as-done task lifecycle and retirement of agent review status ([562caa0](https://github.com/nicsuzor/academicOps/commit/562caa0a87d8eb0911d90c025e64f05b339c9038))
- **enforcement:** design review of premise-check handback format ([77cb7b0](https://github.com/nicsuzor/academicOps/commit/77cb7b0ea75761376691f3b9be6aa49f01578250))
- **enforcement:** design the four rule-handling and escalation fixes ([546002f](https://github.com/nicsuzor/academicOps/commit/546002f50c9797eea9f542f1ede5f8c6f91296d6))
- **enforcement:** hotfix enforcement map into concise rule-to-enforcement-kind cross-reference table ([8ca03d9](https://github.com/nicsuzor/academicOps/commit/8ca03d901adeac8f61dc8b609eb25dc17656ee32))
- **enforcement:** record decision against optimising double handback delivery ([55686fa](https://github.com/nicsuzor/academicOps/commit/55686fac806369ef35b55191336f1e9cbaf35e26))
- **enforcement:** record decision against optimising double handback delivery ([a3f8c3b](https://github.com/nicsuzor/academicOps/commit/a3f8c3bb4a19719055851f504a5a5c719bb865c0))
- **enforcement:** record dialectical review results and defect resolution ([273f89f](https://github.com/nicsuzor/academicOps/commit/273f89f313fdb1c43d24a303c01944d9fc9d0c96))
- **enforcement:** refer to principal as the user under process-not-actor and data-boundaries ([f136704](https://github.com/nicsuzor/academicOps/commit/f13670459263e369fc0006d1b5a161f402f87056))
- **enforcement:** refine release-as-done spec based on strategic review feedback ([387502a](https://github.com/nicsuzor/academicOps/commit/387502a3c14c01765fd7986246f3bd68c3741ff2))
- **enforcement:** refine rule-handling and escalation spec per strategic review ([873d4c6](https://github.com/nicsuzor/academicOps/commit/873d4c6b5401cd7ba0127e66c21eaba4a0288ca0))
- **enforcement:** refine user-scoped rules spec per review feedback ([c33ad69](https://github.com/nicsuzor/academicOps/commit/c33ad6945f3061aad261070a68cf5bfbf973f040))
- **enforcement:** remediate review findings in class spec review design ([13bf46b](https://github.com/nicsuzor/academicOps/commit/13bf46b2d16929cdcbf36ed5bb12ea99c3636a1e))
- **enforcement:** remove personal and persona provenance from double handback decision ([9b3ba69](https://github.com/nicsuzor/academicOps/commit/9b3ba69c0e79919d513956054344025475f9d769))
- **enforcement:** rewrite enforcement map to comply with revised spec schema and inclusion boundaries ([255a422](https://github.com/nicsuzor/academicOps/commit/255a4228a844571eb6a55d7703775b0215cf3a2b))
- **enforcement:** sanitize observation note id in enforcement map ([ebf9b56](https://github.com/nicsuzor/academicOps/commit/ebf9b567a9ec5ecb5ba73af5b2144a2cf1106fd6))
- **enforcement:** source rbg user rules from pkb and distinguish from cope evaluator ([a14ccab](https://github.com/nicsuzor/academicOps/commit/a14ccab649ed1742c429212c3f29014a93da6ec6))
- **enforcement:** specify enforcement map schema and closed inclusion boundary ([8011d70](https://github.com/nicsuzor/academicOps/commit/8011d7087e31b86a1b820117eec359275616b698))
- **enforcement:** specify enforcement map schema and closed inclusion boundary ([c30279b](https://github.com/nicsuzor/academicOps/commit/c30279bcc4014531294017e7209f0f5709f34bbf))
- **enforcement:** specify single source for user-scoped rules ([d1cbc55](https://github.com/nicsuzor/academicOps/commit/d1cbc5596f1948961646a887910dca4edcc74918))
- **enforcement:** strip in-spec provenance block per spec standard ([aeae92a](https://github.com/nicsuzor/academicOps/commit/aeae92a5bd6323b5cda34a420ab27e87f217b3f9))
- **enforcement:** update line pinpoints for maintain-indexes project rule ([f48d5a0](https://github.com/nicsuzor/academicOps/commit/f48d5a0aa21f672b990c4e32eee9272768e40f3b))
- **enforcement:** update line pinpoints for maintain-indexes project rule after merge ([4ea5b11](https://github.com/nicsuzor/academicOps/commit/4ea5b112915a6b6c123bed04981425a94fec2692))
- **ida:** align caller delegation boundaries and receiver interference refusal ([d4179e2](https://github.com/nicsuzor/academicOps/commit/d4179e2325466f96804e656ccaf5d9b693ea5945))
- **ida:** clarify canonical token naming for client sessions vs worker containers ([dcac00d](https://github.com/nicsuzor/academicOps/commit/dcac00d42e80d838bf0a6cd12c5f459d61c96aa3))
- **ida:** inline premise-check report skeleton, basis phrases, and reason grammar ([5809865](https://github.com/nicsuzor/academicOps/commit/58098651cc269f64911356ddc5249a2795df28e9))
- **observability:** add telemetry failure surfacing and session gating spec ([db054da](https://github.com/nicsuzor/academicOps/commit/db054da23133f1391947bfebf5cf5f3b9a85316c))
- **observability:** add telemetry failure surfacing and session gating spec ([05ca0a0](https://github.com/nicsuzor/academicOps/commit/05ca0a003aafbdd82bbaf7c2a2c0e9f019f40807))
- **observability:** address review feedback on telemetry failure spec ([7016403](https://github.com/nicsuzor/academicOps/commit/70164031deb326260490eba045453636569b3d3b))
- **observability:** eliminate stateful connection binding and prioritize explicit session arguments ([d5be300](https://github.com/nicsuzor/academicOps/commit/d5be300a218eef767662cb57f584ee7226b3cfd4))
- **observability:** excise historical comparisons and defect backlog from normative contract ([3c1a781](https://github.com/nicsuzor/academicOps/commit/3c1a7818d190db075b2b3f3578ed00be491dbd3f))
- **observability:** specify caller-session tracing contract for custom MCP servers ([d01657c](https://github.com/nicsuzor/academicOps/commit/d01657cb95ae17b44a474a7626246f55c64a353c))
- **observability:** specify caller-session tracing contract for custom MCP servers ([f88f878](https://github.com/nicsuzor/academicOps/commit/f88f878904740a596433d68d048faccb04f241cc))
- **observability:** specify non-rewriting client handling and option simplicity evaluation ([8b1b96f](https://github.com/nicsuzor/academicOps/commit/8b1b96f45778ab56c0b21378b85af02fa3757bdc))
- **specs:** add aggregated evidence contract flow diagram ([e861293](https://github.com/nicsuzor/academicOps/commit/e861293c9bfb188d6f7737dabac526623c3c3857))
- **specs:** add aggregated evidence contract flow diagram ([49881cb](https://github.com/nicsuzor/academicOps/commit/49881cb2aa2af406e17fbc92369b569a749d94c5))
- **specs:** add PR lifecycle specification and update enforcement map ([f070b6b](https://github.com/nicsuzor/academicOps/commit/f070b6b1e146f310e0bdaa50d093615b5666e3a3))
- **specs:** add spec for offering, filing, and retiring knowledge base facts ([e340d4a](https://github.com/nicsuzor/academicOps/commit/e340d4acd4f685589b789d458539b8de8daf5c8e))
- **specs:** address review comments on startup core routing ([46cf3e2](https://github.com/nicsuzor/academicOps/commit/46cf3e20e1d346bfbb47286466f003d3441dbb12))
- **specs:** align reactions spec with writing-specs and process-not-actor standards ([3bc60ea](https://github.com/nicsuzor/academicOps/commit/3bc60ea7ff80a69c6c37bb72429aadcfe3853fc1))
- **specs:** consolidate current-state-only rule to single canonical carrier ([0342d4d](https://github.com/nicsuzor/academicOps/commit/0342d4d647f076be82110c11a0a692338015bfc3))
- **specs:** correct plan-view step line citations in enforcement map and spec ([5615b90](https://github.com/nicsuzor/academicOps/commit/5615b9028c2af80708d8a38041328d4db34ca7a2))
- **specs:** deduplicate reviewer-class-standard-check index entry in specs/README.md ([c626161](https://github.com/nicsuzor/academicOps/commit/c6261611a88296bc717bfa99c618fe384aaa2c26))
- **specs:** design argument-map rendering as a skill and general tools ([4ef018d](https://github.com/nicsuzor/academicOps/commit/4ef018d19728cab00c49a6370f30d1f0cae64f01))
- **specs:** design argument-map rendering as a skill and general tools ([d1fed46](https://github.com/nicsuzor/academicOps/commit/d1fed464be97c26648b9f83984504e5065088fb2))
- **specs:** design current-state-only project-local rules ([ffd2e20](https://github.com/nicsuzor/academicOps/commit/ffd2e202e298cdffe4ae11f5295626e16e398505))
- **specs:** design current-state-only project-local rules ([4893924](https://github.com/nicsuzor/academicOps/commit/4893924576b2aa11205420ebd049aef6c4945932))
- **specs:** design decision-request axiom clarification ([92cbf68](https://github.com/nicsuzor/academicOps/commit/92cbf682e2a56880ac4104eb4c47ffb364d8a370))
- **specs:** design decision-request axiom clarification ([55324f6](https://github.com/nicsuzor/academicOps/commit/55324f6d33f9ffedfb7c4f664d95aa9d83bc4258))
- **specs:** design enforcement move for ban on related sections in PKB bodies ([cd34d75](https://github.com/nicsuzor/academicOps/commit/cd34d75738758cf4164f069f96f056846b16b2e2))
- **specs:** design enforcement move for ban on related sections in PKB bodies ([7bb64a8](https://github.com/nicsuzor/academicOps/commit/7bb64a86743eed12a560e1ddb2f6ebb549327406))
- **specs:** design face-Ida triage and tracked-request workflow ([863d0fb](https://github.com/nicsuzor/academicOps/commit/863d0fb07f0326b218d7b217b1f03939850cbdcb))
- **specs:** design fault reporting via learn and user-authority task creation rules ([5a09daa](https://github.com/nicsuzor/academicOps/commit/5a09daacef1b8581908d5f3cfe9627c499f56f14))
- **specs:** design framework fix for over-engineered builds ([d05eea8](https://github.com/nicsuzor/academicOps/commit/d05eea8935e988fb2207e9937eaf102b5e637855))
- **specs:** design plan view generation for decomposition ([004c67d](https://github.com/nicsuzor/academicOps/commit/004c67d7e50548ed125b7d779a02f64f77338130))
- **specs:** design plan view generation for decomposition ([84165c5](https://github.com/nicsuzor/academicOps/commit/84165c52246d50fb70a44671cb1f01b5dea9de24))
- **specs:** design proportionate PR review before user approval ([30b4e0b](https://github.com/nicsuzor/academicOps/commit/30b4e0b861dce3d7f9a0331d27749ed4070cc3c0))
- **specs:** design removal of volunteered compliance consequences ([ae0f57d](https://github.com/nicsuzor/academicOps/commit/ae0f57dcf525995c80c9a4c2f199cc7ef9edeef0))
- **specs:** design removal of volunteered compliance consequences ([0b09090](https://github.com/nicsuzor/academicOps/commit/0b09090e6b896af174b706bea42821cb37c74c4e))
- **specs:** design single rule for when a checker reads a source ([321e05b](https://github.com/nicsuzor/academicOps/commit/321e05b6c1feb0799e6ff09e29eb1840c3e6c941))
- **specs:** design single rule for when a checker reads a source ([b66e8a8](https://github.com/nicsuzor/academicOps/commit/b66e8a864c9164f8ecc174d5ae2fdaf2ed325500))
- **specs:** design startup file routing to CORE.md and clean agent definitions ([a8cb4dd](https://github.com/nicsuzor/academicOps/commit/a8cb4ddcc0b14b7b2f87b7253605bf8b930780a2))
- **specs:** design startup file routing to CORE.md and clean agent definitions ([798bb59](https://github.com/nicsuzor/academicOps/commit/798bb59eabc8c85e0020a1063a966dd7680e89d5))
- **specs:** design Telegram reaction handling and shared legend ([6b4b37e](https://github.com/nicsuzor/academicOps/commit/6b4b37ea4488fab464e15fe75d8534b2ac15c972))
- **specs:** index authoritative user task reports in specs/README.md ([4eb363e](https://github.com/nicsuzor/academicOps/commit/4eb363e5dee67c5e7390e51dd0126cb15e07c159))
- **specs:** make durable facts spec generic across agents per review feedback ([eac9a89](https://github.com/nicsuzor/academicOps/commit/eac9a8912726286733cf09787bc4f34c0114450e))
- **specs:** refine argument-map rendering spec to standard and update enforcement map ([d96506f](https://github.com/nicsuzor/academicOps/commit/d96506fe7597dfadf342f5c2cb7f3f38f09237b1))
- **specs:** refine BC-5 build criteria per compliance review ([2524cf4](https://github.com/nicsuzor/academicOps/commit/2524cf47bd28b491d466f17a36d4fc8f05e009b2))
- **specs:** refine design spec and index registration per review feedback ([a735168](https://github.com/nicsuzor/academicOps/commit/a7351682793deb2b34a6e5cb99ba65d64734ae31))
- **specs:** refine evidence contract per review feedback ([eac3ffc](https://github.com/nicsuzor/academicOps/commit/eac3ffcfc61850fccf599cfc8a38097895c2f9fa))
- **specs:** refine menu-proposal design with dynamic sync and spec genre standards ([6a7dfef](https://github.com/nicsuzor/academicOps/commit/6a7dfeffc42c15643024fd5e5f4bdc9cb9d5989f))
- **specs:** refine menu-proposal specification to align with genre standards and API invariants ([38eab2c](https://github.com/nicsuzor/academicOps/commit/38eab2cb7f99803aff8dac8f869cc373679817a7))
- **specs:** refine plan view specification per review feedback ([436f148](https://github.com/nicsuzor/academicOps/commit/436f148c3eb1d3a02a80150ea442f1890c0aef58))
- **specs:** refine specification per writing-specs genre standard ([2656413](https://github.com/nicsuzor/academicOps/commit/2656413f230ce2797c0ebca36d08f78e428bdb48))
- **specs:** refine startup core routing spec per review ([2af7677](https://github.com/nicsuzor/academicOps/commit/2af76779059f27247bcc3888d1504e64bc21ab40))
- **specs:** remove startup core routing from enforcement map per review ([9b10296](https://github.com/nicsuzor/academicOps/commit/9b10296a91f04f4bdfaeb42077924e8c44c29ce6))
- **specs:** remove supervisor tick references and migration logs from specs ([9fd941d](https://github.com/nicsuzor/academicOps/commit/9fd941d9b09e8c4a1c6f387a96dff4404a947408))
- **specs:** resolve merge conflicts and align menu-proposal design with release/v1.0-rc0 ([50756b5](https://github.com/nicsuzor/academicOps/commit/50756b58471716dfab14fa8aae44b84b7f0e8480))
- **specs:** resolve strategic review findings on enforcement extract and worker channels ([46d7e07](https://github.com/nicsuzor/academicOps/commit/46d7e07993564e2141bc06c3eabb5a1bf44d31a6))
- **specs:** restore ida_session and IDA_BRIDGE_TOKEN names in mini app dashboard spec ([bc4c6d6](https://github.com/nicsuzor/academicOps/commit/bc4c6d61bec4160c01ef8ff747388dfeefe204d2))
- **specs:** restore ida_session and IDA_BRIDGE_TOKEN names in mini app dashboard spec ([291214f](https://github.com/nicsuzor/academicOps/commit/291214f6643a9b051cc0d99d7ba03244a7ae7eb2))
- **specs:** specify polecat completion reporting, non-PR QA child rule, and dashboard event waking ([bb9cd89](https://github.com/nicsuzor/academicOps/commit/bb9cd89d7986656ee33a2630e2e374d49a6d72a7))
- **specs:** specify telegram menu-proposal skill and build acceptance criteria ([bcc3808](https://github.com/nicsuzor/academicOps/commit/bcc380805975fa50819d484435823ef317bb07d9))
- **specs:** specify telegram mini app dashboard integration and standalone hosting retirement ([7afc77e](https://github.com/nicsuzor/academicOps/commit/7afc77e59bc9ef4156bd37ca9c1aed12fa51a247))
- **specs:** specify telegram mini app dashboard integration and standalone hosting retirement ([27df47f](https://github.com/nicsuzor/academicOps/commit/27df47fc3232d2b50ffe691b65a3ae3f4f5487c4))
- **specs:** Stage 1 spec for offering, filing, and retiring knowledge base facts ([944b15b](https://github.com/nicsuzor/academicOps/commit/944b15b92a330ce6f3fc6902d0250edeff217dfd))
- **specs:** trim enforcement map extract to satisfy concision invariant ([d7422b2](https://github.com/nicsuzor/academicOps/commit/d7422b2664fb532733ce5b19d63269fb58f27e34))
- **specs:** update evidence contract enforcement spec and fix hook imports and argdown whitespace ([420ef54](https://github.com/nicsuzor/academicOps/commit/420ef543a3df29ef00f808ce9c12ea114c1cc805))
- **telegram:** address review findings on shunt handover spec ([faf95bc](https://github.com/nicsuzor/academicOps/commit/faf95bc378ddaa66c9126b7b5c537e26214a5cb7))
- **telegram:** design four added reaction meanings for shared legend ([9038b35](https://github.com/nicsuzor/academicOps/commit/9038b351b14f41cc1322cba375661b76df88a412))
- **telegram:** design four added reaction meanings for shared legend ([cf8b1dc](https://github.com/nicsuzor/academicOps/commit/cf8b1dc36319cd7956318a6e1f27c74bea701612))
- **telegram:** replace personal name with generic role in reply-button-layout spec ([c69effa](https://github.com/nicsuzor/academicOps/commit/c69effa002b94e9653b54f1d61e7ed0477fc6fdc))
- **telegram:** specify multi-instance discovery and bidirectional action routing for overwhelm dashboard ([f6216f2](https://github.com/nicsuzor/academicOps/commit/f6216f2a34fa84ff607e8cea320201c3ffc9b35f))
- **telegram:** specify multi-instance discovery and bidirectional action routing for overwhelm dashboard ([eafc693](https://github.com/nicsuzor/academicOps/commit/eafc693539254928d41b66b1d70108be2be37f15))
- **telegram:** specify single-command shunt conversation handover ([f246019](https://github.com/nicsuzor/academicOps/commit/f2460195762afc90493b471ae7d99e88b76393db))
- **telegram:** specify single-command shunt conversation handover ([cd9bdba](https://github.com/nicsuzor/academicOps/commit/cd9bdba80aa4b62e6519d4deda3c15a23009960d))
- **telegram:** specify unified pending decisions and owed items view ([9e61a14](https://github.com/nicsuzor/academicOps/commit/9e61a14eabbc3aa834267780c0dc76a3cb3c5f49))
- **telegram:** specify unified pending decisions and owed items view ([f45b9cd](https://github.com/nicsuzor/academicOps/commit/f45b9cd097799f68a7b48a29307d0823b3a58e58))

### CI/CD

- publish every release, candidates included, to main ([2512e14](https://github.com/nicsuzor/academicOps/commit/2512e14697002c3fd7683a1a684afbc37fa771f6))
- publish every release, candidates included, to main ([79387fe](https://github.com/nicsuzor/academicOps/commit/79387fe44741e31b9d9e3b6b135e9d8cfb796102))
- reinstate auto-retargeting of PRs from main to dev ([2b99090](https://github.com/nicsuzor/academicOps/commit/2b9909086dd44f1eb39e9da84b27be6d32646216))
- run the main publish script from the workflow's own commit ([002d22a](https://github.com/nicsuzor/academicOps/commit/002d22ae938d83587bdf8e0fe6b30341954c856c))
- run the main publish script from the workflow's own commit ([da2c59b](https://github.com/nicsuzor/academicOps/commit/da2c59b112e5f24374a9034e20414075687c15d4))

### Tests

- **ida:** add reproducing test for glued result closing fence in premise-check gate ([8b5337d](https://github.com/nicsuzor/academicOps/commit/8b5337d8ba7c799fce0e043802cc48fc6b9bd6ed))

### Miscellaneous

- eliminate duplicate release-as entry in release-please config ([332269a](https://github.com/nicsuzor/academicOps/commit/332269a27fd806635258f9b25bd2913ada418b7e))
- **main:** release 0.10.26 ([57c46e1](https://github.com/nicsuzor/academicOps/commit/57c46e12111ecb2f5bffc8bffca2f8a1197e9082))
- **main:** release 0.10.26 ([ce879d8](https://github.com/nicsuzor/academicOps/commit/ce879d8c9a7f08e72f9bb2a7cdc943db91a7aaa7))
- merge release/v1.0-rc0 into polecat/aops_b88a7d46 ([8700efd](https://github.com/nicsuzor/academicOps/commit/8700efd6a55272016c3a15de03244e8434c38e58))
- merge release/v1.0-rc0 into PR branch ([7934b75](https://github.com/nicsuzor/academicOps/commit/7934b75d8cfdc1f0c0596743dbf59522f8c54a39))
- merge release/v1.0-rc0 into PR branch ([de433db](https://github.com/nicsuzor/academicOps/commit/de433db1b38d38c0541046238c20e987ca12e30b))
- merge release/v1.0-rc0 into PR branch ([c0f369f](https://github.com/nicsuzor/academicOps/commit/c0f369f68df8bdcf652a9d3d0deebf6820f97224))
- merge release/v1.0-rc0 into PR branch ([51926b2](https://github.com/nicsuzor/academicOps/commit/51926b242867a5ff84bb4df25ab4dd8cf9e82350))
- pin next release-please version to 1.0.0 ([e94a8ec](https://github.com/nicsuzor/academicOps/commit/e94a8ecc2c0633485f4250494a0753a035bb6d28))
- pin next release-please version to 1.0.0 ([dfcb554](https://github.com/nicsuzor/academicOps/commit/dfcb554996a008193ea31c3857b977804629a335))
- publish v0.10.26+g18f3fdcd distribution to main [skip ci] ([1a0e85f](https://github.com/nicsuzor/academicOps/commit/1a0e85f9e8b06191bdb6ac1aa14413049939649b))
- publish v0.10.26+g378fc3d3 distribution to main [skip ci] ([70efe33](https://github.com/nicsuzor/academicOps/commit/70efe33567c58eff101a08571717298f1f8f327b))
- publish v0.10.26+g57c46e12 distribution to main [skip ci] ([649b7c2](https://github.com/nicsuzor/academicOps/commit/649b7c22e3a4745da7f588d54a5dbca8992964fa))
- publish v0.10.26+g775cc579 distribution to main [skip ci] ([c9004c9](https://github.com/nicsuzor/academicOps/commit/c9004c93afd70254fefffb2dbb6f344dd87a7b91))
- publish v0.10.26+gc988028e distribution to main [skip ci] ([edf74ed](https://github.com/nicsuzor/academicOps/commit/edf74edd3dfc55730ad0ee9dce702602d7458a1c))
- publish v0.10.26+geafb50e2 distribution to main [skip ci] ([41a92c3](https://github.com/nicsuzor/academicOps/commit/41a92c3ec634a2ca1d51047d96d3ef056a3b9e52))
- publish v1.0-rc14 distribution to main [skip ci] ([76f7386](https://github.com/nicsuzor/academicOps/commit/76f73867af08a9db69101c6065d09f1e903de027))
- publish v1.0-rc15 distribution to main [skip ci] ([bd8dfd1](https://github.com/nicsuzor/academicOps/commit/bd8dfd1f463179db80d0d71ffefc35ade548b540))
- publish v1.0-rc16 distribution to main [skip ci] ([22a4e46](https://github.com/nicsuzor/academicOps/commit/22a4e466ac352d09f636273685845a312ee07a15))
- publish v1.0-rc17 distribution to main [skip ci] ([102a3be](https://github.com/nicsuzor/academicOps/commit/102a3bea8124bca7d3ca362c4b2d33839119d548))
- publish v1.0-rc18 distribution to main [skip ci] ([1514f43](https://github.com/nicsuzor/academicOps/commit/1514f43fa152740b04e129b3166a4c4b07e90b0f))
- **release/v1.0-rc0:** release 0.10.26 ([cecc4a2](https://github.com/nicsuzor/academicOps/commit/cecc4a2ee15d2770308c08ffb28f3c49ce52ee6c))
- **release/v1.0-rc0:** release 0.10.26 ([cf32fe4](https://github.com/nicsuzor/academicOps/commit/cf32fe42f1df6f214a7ab3d5e5ca16d2fb9c11cf))
- **release/v1.0-rc0:** release 0.10.26 ([eafb50e](https://github.com/nicsuzor/academicOps/commit/eafb50e2a590a528909e342fb24099b0cc9e3b0d))
- **release/v1.0-rc0:** release 0.10.26 ([be3a1a8](https://github.com/nicsuzor/academicOps/commit/be3a1a8867d35f6acee656039aca04585ba84b0e))
- **release/v1.0-rc0:** release 1.0.0 ([36b19c1](https://github.com/nicsuzor/academicOps/commit/36b19c1ba013d56590c758d93a3ba3394cb1bb73))
- **release/v1.0-rc0:** release 1.0.0 ([533bc1b](https://github.com/nicsuzor/academicOps/commit/533bc1b9c7441d8a1afc6a0b77b0e63d6d6512ea))
- **templates:** replace Gemini pro model reference with flagship model wording ([ba4e515](https://github.com/nicsuzor/academicOps/commit/ba4e515be2c61ef6166ec3e4dbd08badc6f4ebc8))
- **templates:** replace Gemini pro model reference with flagship model wording ([603f8b0](https://github.com/nicsuzor/academicOps/commit/603f8b0d7b04788457949e0f1806a8b5d5158378))
- update uv.lock for release ([497a960](https://github.com/nicsuzor/academicOps/commit/497a960a9fd174617c6612a4605f378ad007b72c))
- update uv.lock for release ([c46d5b9](https://github.com/nicsuzor/academicOps/commit/c46d5b93450bcc771a259e2aa6385a5a1f97dbb2))
- update uv.lock for release ([121e060](https://github.com/nicsuzor/academicOps/commit/121e060e3d20b2ab369fd2facfafba4265fcf2a0))
- **workflow-library:** require pricers to inspect node links in wf-price-targets ([66dfa1e](https://github.com/nicsuzor/academicOps/commit/66dfa1e16d1713ff80e2bf28e6e08ac3663005eb))
- **workflow-library:** require pricers to inspect node links in wf-price-targets ([c15a797](https://github.com/nicsuzor/academicOps/commit/c15a7975f593c5139002d9489561ad02e16fbd29))

## [1.0.0](https://github.com/nicsuzor/academicOps/compare/v0.10.26...v1.0.0) (2026-11-02)

### Features

- **argument-map:** render argument maps from Argdown source through skill and general tools ([bbe50a2](https://github.com/nicsuzor/academicOps/commit/bbe50a22fda9a9ec113d806c81dd157badd10e54))
- **axioms:** clarify decision-request standard across axioms and downstream instructions ([c514498](https://github.com/nicsuzor/academicOps/commit/c514498e49a3b9025f3019648594ed09f09f82ef))
- **axioms:** clarify exercise-authority axiom to prevent over-engineered builds ([5b5e834](https://github.com/nicsuzor/academicOps/commit/5b5e8344a86100b048f89360143530a349c205fc))
- **checker:** apply single rule for when a checker reads a source ([445096d](https://github.com/nicsuzor/academicOps/commit/445096d920517aab06e3edba386c120518fa22d2))
- **ci:** retarget stray PRs to dev and lock main to release pipeline only ([890e3eb](https://github.com/nicsuzor/academicOps/commit/890e3ebce89a6bb4c523caec70aa6508ab7d8d0a))
- **ci:** retarget stray PRs to dev and lock main to release pipeline only ([57e1df8](https://github.com/nicsuzor/academicOps/commit/57e1df826a838be68afd22b4a466dd4157c80a04))
- **craft:** update instruction standards for personas, budgets, and density ([a7c550e](https://github.com/nicsuzor/academicOps/commit/a7c550e793b0a0c28437082b0f63aded00a1714c))
- **daily:** implement mobile capture triage in daily run and update enforcement map ([0cb59e9](https://github.com/nicsuzor/academicOps/commit/0cb59e903cb9fd30000ca68aa6f3cf4bba3c5829))
- **enforcement:** build class-spec review, runtime composition, and enforcement map discipline ([33118b8](https://github.com/nicsuzor/academicOps/commit/33118b820237e3ccaf528535b31f6623aa1cc4bd))
- **enforcement:** build class-standard check into Marsha's review instructions ([4992d10](https://github.com/nicsuzor/academicOps/commit/4992d10b3fcf1b83b5324643b6203cf11a317a6d))
- **enforcement:** design reviewer class-standard verification across changed files ([8c373dc](https://github.com/nicsuzor/academicOps/commit/8c373dcbb64a93bc897ab51de0670030b49ede3f))
- **enforcement:** design reviewer class-standard verification across changed files ([f9b7cf2](https://github.com/nicsuzor/academicOps/commit/f9b7cf2c2da24750dcca3ec813aafe3f889d37ef))
- **enforcement:** enforce brief satisfiability and reachable report demands ([73b1e8c](https://github.com/nicsuzor/academicOps/commit/73b1e8c046f38e73ab7672eae2050874c8684100))
- **enforcement:** implement decision steps on design research and follow-up structural placement ([8e0382a](https://github.com/nicsuzor/academicOps/commit/8e0382a0f3d1aefe78beff0602b60479c10dc9e8))
- **enforcement:** implement framework fix to prevent over-engineered builds ([a058c06](https://github.com/nicsuzor/academicOps/commit/a058c060d5d0696bfe58b30127ffa7c5b7bbc7d4))
- **enforcement:** implement human readability first universal axiom ([d972d3b](https://github.com/nicsuzor/academicOps/commit/d972d3bbf4735ad78df1835e04f7f6917be300a9))
- **enforcement:** implement premise-check handback format with inline citations ([80c4f89](https://github.com/nicsuzor/academicOps/commit/80c4f8988302f977b2e29b6e169617832c0d3e7d))
- **enforcement:** implement premise-check handback format with inline citations ([ad9322b](https://github.com/nicsuzor/academicOps/commit/ad9322baf0e7202b958d1d42edad38504dea90a2))
- **enforcement:** implement release-as-done lifecycle across instructions, dispatch, and reconcile ([a430d3d](https://github.com/nicsuzor/academicOps/commit/a430d3d9ee88c6a04000046b93dd3c5a08699617))
- **enforcement:** implement the four rule-handling and escalation fixes ([fa2157a](https://github.com/nicsuzor/academicOps/commit/fa2157a385f8462ab26bfb76c61b899f53e6f0c9))
- **ida-telegram:** add accept and decline recommendation buttons to Telegram replies ([1ecb82a](https://github.com/nicsuzor/academicOps/commit/1ecb82ad6b05e6d93d5dd5d9e3ab401c19ec0e52))
- **ida-telegram:** add accept and decline recommendation buttons to Telegram replies ([c9f9085](https://github.com/nicsuzor/academicOps/commit/c9f90852b36ecd1009487e90bdad57163de305e3))
- **ida-telegram:** add Reasons button and multi-level argument chain response ([d2e4bba](https://github.com/nicsuzor/academicOps/commit/d2e4bbaf07e33517b8a02fc72f5b80d21e3a842b))
- **ida-telegram:** add Reasons button and multi-level argument chain response ([829d9b3](https://github.com/nicsuzor/academicOps/commit/829d9b3d3c02f8873ee0104fe5b868a90bb0b350))
- **ida-telegram:** add refresh-questions skill in telegram plugin ([c988028](https://github.com/nicsuzor/academicOps/commit/c988028eeb586c38ac1882822fd325c55b70c454))
- **ida-telegram:** add refresh-questions skill in telegram plugin ([#3201](https://github.com/nicsuzor/academicOps/issues/3201)) ([7fee84c](https://github.com/nicsuzor/academicOps/commit/7fee84ccdd3c222e0daa5f88d5f8028aec1bb006))
- **ida-telegram:** add rename_thread tool for Telegram forum topics ([0d3a494](https://github.com/nicsuzor/academicOps/commit/0d3a494986c7a54552182e8e7774be196639287a))
- **ida-telegram:** build menu-proposal skill and dynamic command synchronization ([d419740](https://github.com/nicsuzor/academicOps/commit/d419740569f21dd489e87dc3f849e606772e140b))
- **ida-telegram:** customisable reply button layout and consolidated predefined row ([c54566d](https://github.com/nicsuzor/academicOps/commit/c54566db71f85ad286a0b2da357cbead14696f5b))
- **ida-telegram:** dynamically build single shared command menu from installed skills ([df850ef](https://github.com/nicsuzor/academicOps/commit/df850ef2cc0ff39eabebc88164e36ebd97daa385))
- **ida-telegram:** dynamically build single shared command menu from installed skills ([e1f03ad](https://github.com/nicsuzor/academicOps/commit/e1f03ad9f491c84c80facd0afa5045f1e4f591b2))
- **ida-telegram:** implement Telegram-authoritative reaction handling and shared legend ([1d7ee2b](https://github.com/nicsuzor/academicOps/commit/1d7ee2bc89e4c72394a896ffe0d8934b09f11a8c))
- **ida-telegram:** implement Telegram-authoritative reaction handling and shared legend ([08cd9c7](https://github.com/nicsuzor/academicOps/commit/08cd9c77bf9382fd45d4c4273147476d1f7b5214))
- **ida-telegram:** normalize hyphenated commands and enforce interactive session boundaries ([4abf6b6](https://github.com/nicsuzor/academicOps/commit/4abf6b60578d403a3dd9782dfff62b187bda832b))
- **ida-telegram:** specify Telegram menu proposal workflow and add menu-proposal skill ([a6cd383](https://github.com/nicsuzor/academicOps/commit/a6cd383720b8f864354e92488725efb42501d263))
- **ida-telegram:** update Prime and Strategic command menus and add /daily ([37aba54](https://github.com/nicsuzor/academicOps/commit/37aba54aaeda4165ab6f503b155b69f923bd48bc))
- **ida:learn:** sharpen root-cause framework failure and active-voice rules ([d8d584c](https://github.com/nicsuzor/academicOps/commit/d8d584c39d57c1fc574a434a3f2f015379439bca))
- **ida:workflow-library:** add wf-refresh-questions template ([c237cbe](https://github.com/nicsuzor/academicOps/commit/c237cbe0a426f87f12569f7a66385ba59fc88511))
- **ida:** add dispatch-queue workflow -- ranked ready list, user choice, dispatch via the dispatcher ([26a7da2](https://github.com/nicsuzor/academicOps/commit/26a7da2f121089ad199ed9fa6f995ff322670aee))
- **ida:** add plan view generation and redrawing step to decompose skill ([c15b8ed](https://github.com/nicsuzor/academicOps/commit/c15b8edff0bcaf42769e1bc075e3b70791561d62))
- **ida:** bind task creation to user authority and route faults to learn ([fbb82ad](https://github.com/nicsuzor/academicOps/commit/fbb82adc038d2a2ff560305a54db646689523305))
- **ida:** dispatch-queue workflow -- Pauli finds ready tasks, Ida shows a ranked list, Sara dispatches ([a13e457](https://github.com/nicsuzor/academicOps/commit/a13e457cc5b9e1762fcb8ee671c28a486ed09153))
- **ida:** draw the planning skills by object and give them to Pauli ([f38cdf7](https://github.com/nicsuzor/academicOps/commit/f38cdf72a0b4bc02f1877269c8b1644b116064c4))
- **ida:** draw the planning skills by object and give them to Pauli ([50ca77d](https://github.com/nicsuzor/academicOps/commit/50ca77d38775aede18d4b07f411bfd19a0ce5195))
- **ida:** refine dialectical review roles, supervisor proportionality, and Pauli PKB guidance ([d172260](https://github.com/nicsuzor/academicOps/commit/d17226017f399544e5362b89218217f8e034eb29))
- **ida:** strike baseless doubts and find out by doing ([664756f](https://github.com/nicsuzor/academicOps/commit/664756f89495e8fb84bd47416b30d39da912c43b))
- **ida:** strike baseless doubts and find out by doing ([9b2719e](https://github.com/nicsuzor/academicOps/commit/9b2719e4465a7d16f94b2e2b7516cc81b0927770))
- **instructions:** carry out direct user instructions without merit re-ruling ([93a68ae](https://github.com/nicsuzor/academicOps/commit/93a68aed1eddc97be320e667acea4a54bcad1952))
- **instructions:** carry out direct user instructions without merit re-ruling ([a7c847c](https://github.com/nicsuzor/academicOps/commit/a7c847c589f7e6e92e777581ec657bf65288943d))
- **instructions:** retire polecat socket push and enforce non-PR QA child rule ([52bcbe3](https://github.com/nicsuzor/academicOps/commit/52bcbe3d9ade93f8f2c901962e71993af7fe6a95))
- **instructions:** retire polecat socket push and enforce non-PR QA child rule ([3b04da6](https://github.com/nicsuzor/academicOps/commit/3b04da620555b0e5172dce509bf7646724c19a78))
- **learn:** treat login and authentication failures as configuration failures ([#3393](https://github.com/nicsuzor/academicOps/issues/3393)) ([e147947](https://github.com/nicsuzor/academicOps/commit/e14794763c1e3e484238941f7026e444e6d1aa89))
- **observability:** align session ID and conversation ID terminology and hook resolution ([cc35d65](https://github.com/nicsuzor/academicOps/commit/cc35d6501b1d4cdc5eda823892262f1a97ef4ef5))
- **observability:** eliminate duplicate hook.raw_payload from aops-debug spans ([41eb4de](https://github.com/nicsuzor/academicOps/commit/41eb4de6015431285cb9d47ea7f79af4ec8f6e8c))
- **observability:** link subagents and hand-backs into one Phoenix session ([775cc57](https://github.com/nicsuzor/academicOps/commit/775cc579255eccbda9c75ddf3017d9e4bd49064e))
- **observability:** link subagents and hand-backs into one Phoenix session ([7d05c65](https://github.com/nicsuzor/academicOps/commit/7d05c6563344be752a4078da9fc293de198ce31c))
- **observability:** link subagents and hand-backs into one Phoenix session ([#3301](https://github.com/nicsuzor/academicOps/issues/3301)) ([623f06e](https://github.com/nicsuzor/academicOps/commit/623f06e4450d395e49a509b5c3744c2f2d9bba64))
- **observability:** strip hook payload content from debug OTel spans ([a5688d2](https://github.com/nicsuzor/academicOps/commit/a5688d25f3f83f48bd6982bed00567a50205fa1b))
- **observability:** strip hook payload content from debug OTel spans ([78cf146](https://github.com/nicsuzor/academicOps/commit/78cf146aa307693ad980df34e38b0a970906bb2e))
- **premise-check:** add fidelity procedure and departures pairing for specified constructs ([b50ec96](https://github.com/nicsuzor/academicOps/commit/b50ec96bfea805fc7a3c01d265359d5c2887507f))
- **premise-check:** add fidelity procedure and departures pairing for specified constructs ([378fc3d](https://github.com/nicsuzor/academicOps/commit/378fc3d3f9da6bdae4017dcbff23db477cf2df00))
- **premise-check:** add fidelity procedure and departures pairing for specified constructs ([1928aeb](https://github.com/nicsuzor/academicOps/commit/1928aeb786326cd5b7e69802689ddfd02e620bd6))
- **rbg:** implement single source of truth for user-scoped rules via COPE_USER_RULES_DIR ([b1560f7](https://github.com/nicsuzor/academicOps/commit/b1560f70e89f56b9ec07d3bdd5db9b40482679c6)), closes [#3133](https://github.com/nicsuzor/academicOps/issues/3133) [#3134](https://github.com/nicsuzor/academicOps/issues/3134)
- **reify:** build outcome-oriented task contracts and full-context file inspection ([3fe6361](https://github.com/nicsuzor/academicOps/commit/3fe6361effed00b7ee44d14e3859d0a9c1e35cdb)), closes [#3157](https://github.com/nicsuzor/academicOps/issues/3157)
- **reify:** outcome-oriented task reification and full-context file inspection ([eb42a43](https://github.com/nicsuzor/academicOps/commit/eb42a439322416896a701ac17a7c317daa250992))
- **rules:** carry framework-failure root cause and delivery-based dropped rule into instructions ([5d068d6](https://github.com/nicsuzor/academicOps/commit/5d068d640c05453b58e15c7fcdae8f898ed4de4f))
- **rules:** carry framework-failure root cause and delivery-based dropped rule into instructions ([d0e1bcb](https://github.com/nicsuzor/academicOps/commit/d0e1bcbe8ddd302604755fb3929aeea777c26bb5))
- **rules:** implement current-state-only project-local rules ([e4368f9](https://github.com/nicsuzor/academicOps/commit/e4368f991a5a97a65d0fe8d2e0fbb7df5b7fdb65))
- **session-trace:** link each transcript turn to its Phoenix span and session ([5303644](https://github.com/nicsuzor/academicOps/commit/5303644338758fc955485989c08d775659cc813f))
- **session-trace:** link each transcript turn to its Phoenix span and session ([8c26810](https://github.com/nicsuzor/academicOps/commit/8c268102c1167e96e6214981e1f0adacb3df37af))
- **telegram:** cut Mini App over to Overwhelm Dashboard and retire standalone static serving ([76146a3](https://github.com/nicsuzor/academicOps/commit/76146a3474650e326354ed6666119bf9bd908016))
- **telegram:** cut Mini App over to Overwhelm Dashboard and retire standalone static serving ([ba4c1ff](https://github.com/nicsuzor/academicOps/commit/ba4c1ff07ebef98ab045ec84092ff7aca379c9d5))
- **testing:** enforce outputs-not-contents in testing rule, TDD workflow, and enforcement map ([807269f](https://github.com/nicsuzor/academicOps/commit/807269f3b41ca838d30c6c84e4e8d4ed4cbb22e6))
- **workflows:** add project-local and universal PR move-along and sweep workflows ([6f8a943](https://github.com/nicsuzor/academicOps/commit/6f8a943727fc004c83035449025021e919a600c2))
- **workflows:** design daily-run mobile capture triage in capture-intake spec ([f915084](https://github.com/nicsuzor/academicOps/commit/f91508441c6741f546cd047797582b3cbec2cbac))
- **workflows:** design daily-run mobile capture triage in capture-intake spec ([1496794](https://github.com/nicsuzor/academicOps/commit/14967943819737f8a8a0b570b15bbdf554669700))
- **workflows:** enforce proportionate review before pull request approval ([aacc931](https://github.com/nicsuzor/academicOps/commit/aacc931cb489403fd95a45f238728981715647d9))
- **workflows:** implement dialectical review template and retire wf-review ([5adc4d6](https://github.com/nicsuzor/academicOps/commit/5adc4d6d87cd03183f4029107fb7b3bf8c422681))
- **workflows:** make PR creation instructions modular and focus descriptions on approach ([b08a6d9](https://github.com/nicsuzor/academicOps/commit/b08a6d98ed620e7c91693194ce1736c82efbc198))
- **workflows:** make PRs require only green checks and review before approval ([f3e34f8](https://github.com/nicsuzor/academicOps/commit/f3e34f88a2787d0ac6fdd7a00f5574c2615ef28a))
- **workflows:** make PRs require only green checks and review before approval ([59f6d9f](https://github.com/nicsuzor/academicOps/commit/59f6d9fbc87ef6cd66f48d61d35012f9ba518c20))
- **workflows:** mark draft PRs ready for review on code step completion ([bdd21ea](https://github.com/nicsuzor/academicOps/commit/bdd21ea99dd4a465444aaa44fdf99e03f165c870))
- **workflows:** mark draft PRs ready for review on code step completion ([0844744](https://github.com/nicsuzor/academicOps/commit/0844744ab17c487f265b7b3cbe8359aef39abbbd))
- **workflows:** specify dialectical review as default review workflow ([76c972c](https://github.com/nicsuzor/academicOps/commit/76c972c538b428e6c6c7db27e6d24e875f336938))
- **workflows:** specify dialectical review as default review workflow ([efccfa8](https://github.com/nicsuzor/academicOps/commit/efccfa8f52b419859c9b6d4506644b3ef483debe))
- **workflows:** support single-worker parallel fan-out mode in PR sweep and move-along workflows ([e318a55](https://github.com/nicsuzor/academicOps/commit/e318a55037ec93fc64de0e1c9d19fe25c912d365))
- **workflows:** unify spec-then-build lifecycle on one draft-then-ready PR ([bd25f01](https://github.com/nicsuzor/academicOps/commit/bd25f01427ece53820a019784eb573b49d861b03))
- **workflows:** unify spec-then-build lifecycle on one draft-then-ready PR ([141d5fa](https://github.com/nicsuzor/academicOps/commit/141d5faae62fd0f2eee52ee7edc15100f88c89b1))

### Bug Fixes

- **daily:** make PKB tpl_daily the only daily note template ([6eed20d](https://github.com/nicsuzor/academicOps/commit/6eed20d1fafc0f52727b0ce987e6cfd2c6187ca0))
- **daily:** remove daily skill in favor of PKB template ([5ba2ea3](https://github.com/nicsuzor/academicOps/commit/5ba2ea334a0926a0579b97b6c7965d20817bc248))
- **daily:** stop daily workflow from reading traces or trace store ([4d61f5a](https://github.com/nicsuzor/academicOps/commit/4d61f5a75a6bff523a74fe6df1459a82d778f7b8))
- **enforcement:** correct relative link to governing spec and tighten positive phrasing ([bfbbbb0](https://github.com/nicsuzor/academicOps/commit/bfbbbb04ea449cf77c3b3c60c0c56786fee849fc))
- **enforcement:** hotfix enforcement map into concise rule-to-enforcement-kind cross-reference table ([f8bc57e](https://github.com/nicsuzor/academicOps/commit/f8bc57e95734c3528954229bfb3d304773c440a7))
- **fault-reporting:** disable mechanical hook and move fault reporting to CORE.md ([0c4ca16](https://github.com/nicsuzor/academicOps/commit/0c4ca16bd0890727676cd6ecf73b0f07ea311bb6))
- **hydration:** authenticate crew/local sessions and handle AGY session-start hooks ([#3218](https://github.com/nicsuzor/academicOps/issues/3218)) ([18f3fdc](https://github.com/nicsuzor/academicOps/commit/18f3fdcdf3c5ad7c0b8c4b86d5ff2bd7db91bb8d))
- **hydration:** skip AGY session-start hooks and handle session expiry ([#3218](https://github.com/nicsuzor/academicOps/issues/3218)) ([c6d5800](https://github.com/nicsuzor/academicOps/commit/c6d58001a4245b63d0bb8a20851059535f5b9d7b))
- **ida-telegram:** acknowledge taps on caller-supplied reply buttons immediately ([625c5e7](https://github.com/nicsuzor/academicOps/commit/625c5e7f9d49c435fdfc2fbb4186306c6a48ad71)), closes [#3339](https://github.com/nicsuzor/academicOps/issues/3339) [#3340](https://github.com/nicsuzor/academicOps/issues/3340)
- **ida-telegram:** allow multi-request sessions and enforce issuer check in Cloudflare Access JWT verification ([d355e53](https://github.com/nicsuzor/academicOps/commit/d355e53e7efc421edc868b0ec74c95b20d70dfd2))
- **ida-telegram:** allow multi-request sessions and enforce issuer check in Cloudflare Access JWT verification ([783485d](https://github.com/nicsuzor/academicOps/commit/783485d15532f4d9c4bfaedb97abe2ab01b34a9a))
- **ida-telegram:** default to threaded conversations in forum topics ([bd0d428](https://github.com/nicsuzor/academicOps/commit/bd0d428c5b4f9066fb4a13bcb0e2a83e8652c773))
- **ida-telegram:** default to threaded conversations in forum topics ([2bd094a](https://github.com/nicsuzor/academicOps/commit/2bd094a1470dd6f0988a737b197399bb0b4a29ee))
- **ida-telegram:** remediate review findings on unified command menu ([955317c](https://github.com/nicsuzor/academicOps/commit/955317c30c145f89e61f028ea3c7ed62e66d16c8))
- **ida-telegram:** replace invalid cat reaction with whale for polecat dispatch ([#3402](https://github.com/nicsuzor/academicOps/issues/3402)) ([0ffdcad](https://github.com/nicsuzor/academicOps/commit/0ffdcad38ab844882d1318f932bb13b11752d518))
- **ida-telegram:** resolve voice command candidate search for speak.sh and transcribe.sh ([016376a](https://github.com/nicsuzor/academicOps/commit/016376a007e7998eb625236477e37b97271baed8))
- **ida-telegram:** verify Cloudflare Access JWT assertions on web API ([a0c1966](https://github.com/nicsuzor/academicOps/commit/a0c1966bcd85d56edc80376fbdc4be7c5ea00a05))
- **ida-telegram:** verify Cloudflare Access JWT assertions on web API ([966b7b8](https://github.com/nicsuzor/academicOps/commit/966b7b8dd484133a93ba834a4f491db5273db555)), closes [#3119](https://github.com/nicsuzor/academicOps/issues/3119)
- **ida:** address review remediations for MCP caller session injection ([d05c226](https://github.com/nicsuzor/academicOps/commit/d05c226d15fdc90a5ea4bc3fe1079cb9d1ded9bf))
- **ida:** adopt gender-neutral phrasing in planning skills and specs ([510f1f0](https://github.com/nicsuzor/academicOps/commit/510f1f07ca17480b2e2d9d1fb4fe8c92bce2e4a5))
- **ida:** adopt gender-neutral phrasing in planning skills and specs ([0022f05](https://github.com/nicsuzor/academicOps/commit/0022f05bd9e2560006e4a58e7775e8a7bbfb2d12))
- **ida:** inject _session only into MCP servers that consume it ([8e8db70](https://github.com/nicsuzor/academicOps/commit/8e8db701f339e305dd522468ceb12d43fe4f4deb))
- **ida:** inject _session only into MCP servers that consume it ([846e371](https://github.com/nicsuzor/academicOps/commit/846e371e4cddbee9f36d88a5e9b4d2e2c3b6896f))
- **ida:** premise-check reminders call its form a restricted subset of Argdown, not 'not public Argdown' (hotfix, [#3228](https://github.com/nicsuzor/academicOps/issues/3228)) ([#3410](https://github.com/nicsuzor/academicOps/issues/3410)) ([230ba55](https://github.com/nicsuzor/academicOps/commit/230ba5545c6a21c8cdfb70954e8b35dc05accd24))
- **ida:** reminders tell agents to load premise-check before writing or checking ([#3228](https://github.com/nicsuzor/academicOps/issues/3228)) ([#3409](https://github.com/nicsuzor/academicOps/issues/3409)) ([a77a54d](https://github.com/nicsuzor/academicOps/commit/a77a54db0588962cb6681f13d5a937d4adc66bbd))
- **instructions:** strip external system implementation details from sara and dispatch ([aac1eb4](https://github.com/nicsuzor/academicOps/commit/aac1eb462da89b5feedf26873a3a94536be87161))
- **premise-check:** dedent indented hand-backs and refuse unparsable blocks ([b288269](https://github.com/nicsuzor/academicOps/commit/b2882696faf611613b02fc5e47148f13dc978453))
- **premise-check:** dedent indented hand-backs and refuse unparsable blocks ([a9b2dd6](https://github.com/nicsuzor/academicOps/commit/a9b2dd62628280bd83fe3a8ec73dadb3323e247c))
- **premise-check:** handle indented premise continuation lines and scrub test comment ([3545009](https://github.com/nicsuzor/academicOps/commit/3545009dead464344d87acdfcd705a1a55132869))
- **premise-check:** support unified block shape, transport decoding, and named refusal defects ([#3401](https://github.com/nicsuzor/academicOps/issues/3401)) ([779b9f7](https://github.com/nicsuzor/academicOps/commit/779b9f703cb7179fa6bab667eaaa4cdab2315f76))
- **premise-check:** tolerate meaning-free whitespace in report argument readers ([169a43d](https://github.com/nicsuzor/academicOps/commit/169a43ddd3c37ca2b1d5b7e1bec547b7aaac2043))
- **premise-check:** tolerate meaning-free whitespace in report argument readers ([9fe3f20](https://github.com/nicsuzor/academicOps/commit/9fe3f20d0c1a165d2c61e332319ee0194b9e39c9))
- **rbg:** generate and verify axioms README index to prevent drift ([0a3a85b](https://github.com/nicsuzor/academicOps/commit/0a3a85b3e0a07a4dfa676fd882758602d4a7e8e7))
- **rbg:** generate and verify axioms README index to prevent drift ([bf934ca](https://github.com/nicsuzor/academicOps/commit/bf934ca104b5c80241e866aa4c438def97038b84)), closes [#3136](https://github.com/nicsuzor/academicOps/issues/3136)
- **reify:** excise inlined QA follow-up rules, Non-PR QA child rule, and invalid spec anchor ([2f1bb70](https://github.com/nicsuzor/academicOps/commit/2f1bb70b28bd63430e6158214394fe3b0ff3df7b))
- **reify:** restore task-writing requirements, Non-PR QA child rule, and pinpoints ([824322c](https://github.com/nicsuzor/academicOps/commit/824322c808a34b84ad46c5ce7c0bca1ef06f4bca))
- **reify:** restore worker-task-writing rules and align enforcement map pinpoints ([c71edeb](https://github.com/nicsuzor/academicOps/commit/c71edeba6ae9199665391066dcf5dee08212f960))
- **release:** authenticate publish to main under GITHUB_TOKEN integration and address review findings ([44af95b](https://github.com/nicsuzor/academicOps/commit/44af95b1e329af689b5c7568a39044b197585b16))
- **release:** carry stray main merges into release/v1.0-rc0 ([37676fe](https://github.com/nicsuzor/academicOps/commit/37676fe5352e98d046f09cb53bdca8338a58f9f7))
- **review:** make expert reviewer fail fail combined verdict ([#3217](https://github.com/nicsuzor/academicOps/issues/3217)) ([#3222](https://github.com/nicsuzor/academicOps/issues/3222)) ([e09cda9](https://github.com/nicsuzor/academicOps/commit/e09cda9a2049ee457b5c3263cde34af05d76e11e))
- **rules:** move daily dropped-rule changes to PKB tpl_daily ([58fbd73](https://github.com/nicsuzor/academicOps/commit/58fbd73b45d396f7f912204c44d04298bd6cf7e9))
- **rules:** replace mechanical index checks with general project rule to maintain indexes ([8fbeda5](https://github.com/nicsuzor/academicOps/commit/8fbeda535ad9316e9a035e5705446d8e4bf6e025))
- **session-trace:** correct stale Phoenix SQL recipes; add file-first cross-session search ([#3221](https://github.com/nicsuzor/academicOps/issues/3221)) ([c78ae0b](https://github.com/nicsuzor/academicOps/commit/c78ae0b0bd8a5d131286beb2890c1fe86f1d835b))
- **specs:** align enforcement map rows with map inclusion and concision spec ([53445f2](https://github.com/nicsuzor/academicOps/commit/53445f2e8ffb60f7924e1bbf15fa76deb5cf1637))
- **specs:** align enforcement map rows with map inclusion and concision spec ([45e785e](https://github.com/nicsuzor/academicOps/commit/45e785e9893ab135fa8b43e21bc3daed75f15332))
- **telegram:** remove backward-compatibility fallback routing and silent resolution defaults ([0eee68d](https://github.com/nicsuzor/academicOps/commit/0eee68d80c9e1e8558ca210d832dadb294b76a2c))
- **templates:** preserve specification approval requirement before implementation ([e3ecfc0](https://github.com/nicsuzor/academicOps/commit/e3ecfc056200c74a9d65e2b37d59cbc3bf63af47))
- **tests:** scrub internal tracking ID from test header comment ([4f1c856](https://github.com/nicsuzor/academicOps/commit/4f1c856714646bbb063d32cabdfaeb7d968d1d27))
- **tracer:** stop turn roots repeating an earlier prompt on unprompted turns ([689b501](https://github.com/nicsuzor/academicOps/commit/689b501de48efbfd69814e5ddb80bb92d50e0585))
- **tracer:** stop turn roots repeating an earlier prompt on unprompted turns ([de02711](https://github.com/nicsuzor/academicOps/commit/de027119e44f06f8b3dbdf8e395ad0371f43dea2))
- **workflow-library:** route plans and designs to PKB in workflow templates ([135e85a](https://github.com/nicsuzor/academicOps/commit/135e85ac9035fc115cb22c3d65300ef7e8de5999))
- **workflow-library:** route plans and designs to PKB instead of repo markdown files ([f9eac36](https://github.com/nicsuzor/academicOps/commit/f9eac36a943bdb2dd8ccf44c1656eafec39fa922))
- **workflow:** remove worker review release instructions and update enforcement citation ([2e34042](https://github.com/nicsuzor/academicOps/commit/2e3404206a4d3819026c91ad551a602f19d12b68))
- **workflows:** configuration is not code that executes; it owes no test ([ffef475](https://github.com/nicsuzor/academicOps/commit/ffef47584537df05a75466bbdc0677b4e69d3cbd))
- **workflows:** configuration owes no test ([9c82f62](https://github.com/nicsuzor/academicOps/commit/9c82f626480b87296265246096f3c3b84f210bb0))
- **workflows:** restore canonical enforcement files from release/v1.0-rc0 ([c3e3c31](https://github.com/nicsuzor/academicOps/commit/c3e3c31790bbdb7949358f46dd6fef35bfb12aac))

### Code Refactoring

- **agents:** route to CORE.md through startup files only and clean agent definitions ([a44b99f](https://github.com/nicsuzor/academicOps/commit/a44b99fdacb32a4ae41e72a4357157dbc55e3ab2))
- **argument-map:** remove deprecation notes and delete deprecated scripts ([9581850](https://github.com/nicsuzor/academicOps/commit/958185028c47219c7c1d0bafee7d5bd749bb0983))
- **axioms:** delete content test and remove axiom cross-references ([7828639](https://github.com/nicsuzor/academicOps/commit/782863980cb00f75b360c84a79d43cac8733ecc3))
- **ida-telegram:** move question sweep to refresh-questions skill in telegram plugin ([0d4d1f2](https://github.com/nicsuzor/academicOps/commit/0d4d1f2db6ac426a1454e5a9d19c1d68ea79c5c2))
- **ida-telegram:** replace proposal engine with agent workflow and align spec ([a82ef1c](https://github.com/nicsuzor/academicOps/commit/a82ef1c3f9e5b1b3d7743c2f68fbdf6a1456c1b7))
- **ida:** remove PKB_MCP_HEADERS and standardize on canonical token pairs ([875a871](https://github.com/nicsuzor/academicOps/commit/875a871d91744c686e65ad98dea472dbca0e1ba1))
- **ida:** remove PKB_MCP_HEADERS and standardize on canonical token pairs ([a4d8fc4](https://github.com/nicsuzor/academicOps/commit/a4d8fc4dbc0ed2efb1bf94aa42d64e780393b552))
- **ida:** standardize prompt hydration on single canonical token pair ([9f42720](https://github.com/nicsuzor/academicOps/commit/9f4272075d7f2d2d4a4ef768d8bb68cbc68f2949))
- **reify:** rewrite reify skill to compose modular workflows and clean enforcement map ([8288702](https://github.com/nicsuzor/academicOps/commit/8288702200de811027ce4037c887a81e75d97da3))
- **specs:** align capture-intake spec with spec genre standard ([54e3f74](https://github.com/nicsuzor/academicOps/commit/54e3f74e35caf2f1002e52cddb2e3970674037f2))
- **templates:** add directive that issues belong in comments not specs ([84edaad](https://github.com/nicsuzor/academicOps/commit/84edaadc2c3b18c90968638685b0f25f028dc4bb))
- **templates:** revise PR template for clarity and concision ([cecea63](https://github.com/nicsuzor/academicOps/commit/cecea6374dca575faf37611e5038e56f06e0750f))
- **templates:** revise PR template for clarity and concision ([e7f2416](https://github.com/nicsuzor/academicOps/commit/e7f24169a8c6d289525cb5dbf9f1622cd46ae845))
- **workflows:** abstract integration base branch to CORE.md and clean enforcement map ([1cb4193](https://github.com/nicsuzor/academicOps/commit/1cb41931f646a024854e6d64bce3d7b89791dd0a))
- **workflows:** place review process in workflow templates and strip from skills ([6a5559d](https://github.com/nicsuzor/academicOps/commit/6a5559d72c533d0b5a6e2964bbc4dce593e55cda))
- **workflows:** reframe sweep to parallel fan-out and decouple triage from execution ([86f644b](https://github.com/nicsuzor/academicOps/commit/86f644bf9affea054abb9d02b0c14bbf9312d554))
- **workflows:** remove enforcement map edits and strip workflow cross-references ([39e7251](https://github.com/nicsuzor/academicOps/commit/39e7251c3aec8bf5cd64a722ebfc6708eddbb400))
- **workflows:** simplify review requirement to proportionate selection in major workflows ([23c38e1](https://github.com/nicsuzor/academicOps/commit/23c38e1b554f2b3a81b4cad6902b94f9f53a1f20))
- **workflows:** streamline default review spec and update enforcement spec ([7f34b6b](https://github.com/nicsuzor/academicOps/commit/7f34b6b4c6ca162c282cd8e75724f0fdba3b63b0))

### Documentation

- **craft:** incorporate PR review feedback for references, descriptions, and intro ([53a0905](https://github.com/nicsuzor/academicOps/commit/53a09056b86350cfce07b7951c2bdf3da66e1601))
- **dump:** conform description to affirmative-first 75% budget and add contrastive redirect ([fce6002](https://github.com/nicsuzor/academicOps/commit/fce600226209f0bf90ad1df19097795883838490))
- **enforcement:** address review findings on handback format design ([f92d4f6](https://github.com/nicsuzor/academicOps/commit/f92d4f65ef2e1a0cd91527f1daa008bd4446266a))
- **enforcement:** align enforcement.md and ENFORCEMENT-MAP pinpoints with modular reify ([4359fe4](https://github.com/nicsuzor/academicOps/commit/4359fe48722993331445d9a5f699635c3c89bed1))
- **enforcement:** align spec and tests with writing and testing standards ([e040a3b](https://github.com/nicsuzor/academicOps/commit/e040a3b1fca02b193c0dd71f9cbffb44213f567e))
- **enforcement:** align with companion specs, scrub provenance, and refine invariants ([6256ca8](https://github.com/nicsuzor/academicOps/commit/6256ca8a7c72a20425de9f6be611430ebe6aed95))
- **enforcement:** cut double handback decision to decision and reason only ([18e92c5](https://github.com/nicsuzor/academicOps/commit/18e92c5e14d07d8a7fa04fab9580eb15c45fa21f))
- **enforcement:** design brief satisfiability and report demand boundaries ([88ea3bd](https://github.com/nicsuzor/academicOps/commit/88ea3bd1ffd31201c7183c1e98f2aa712cbd2455))
- **enforcement:** design brief satisfiability and report demand boundaries ([2bb3b64](https://github.com/nicsuzor/academicOps/commit/2bb3b64952790d0e5125ea7ea27c10065e4d4c79))
- **enforcement:** design class-spec review, runtime composition, and enforcement map discipline ([2f1f8e6](https://github.com/nicsuzor/academicOps/commit/2f1f8e697e1099fea4abeb59eeb5adfa1b1823dd))
- **enforcement:** design complete daily run step execution enforcement ([#3290](https://github.com/nicsuzor/academicOps/issues/3290)) ([a2f5891](https://github.com/nicsuzor/academicOps/commit/a2f58911ff52d6c86fec5928eaabd384682cd05a))
- **enforcement:** design decision steps on design research and follow-up placement ([5186077](https://github.com/nicsuzor/academicOps/commit/5186077e38c9a00a4f2aae805e9e09ba19734c2b))
- **enforcement:** design decision steps on design research and follow-up placement ([d0dbc1b](https://github.com/nicsuzor/academicOps/commit/d0dbc1bfc3a0863934efe68a7c082f5361248ce0))
- **enforcement:** design direct user instruction execution and authority boundary ([ca4b66d](https://github.com/nicsuzor/academicOps/commit/ca4b66d04f152d8fc159f05588bb2a09d41dafc5))
- **enforcement:** design framework-only enforcement line and removal inventory ([031acaa](https://github.com/nicsuzor/academicOps/commit/031acaabd8e5866b8c27041de6f2f556cb179d61))
- **enforcement:** design framework-only enforcement line and removal inventory ([10ff47d](https://github.com/nicsuzor/academicOps/commit/10ff47deeb8b7e45bd68b0b940ca4931d80c7a21))
- **enforcement:** design human readability first universal axiom ([1784478](https://github.com/nicsuzor/academicOps/commit/1784478b2e232d108b34479b284c1a2c70d39ddb))
- **enforcement:** design outcome-oriented task reification and full-context file inspection ([b3df8aa](https://github.com/nicsuzor/academicOps/commit/b3df8aae7b144adb97d1222bf82847753976704b)), closes [#3157](https://github.com/nicsuzor/academicOps/issues/3157)
- **enforcement:** design outputs-not-contents testing rule and workflow integration ([f5f676b](https://github.com/nicsuzor/academicOps/commit/f5f676bbc2806224c95be6ab4bcaf1accbb20316))
- **enforcement:** design outputs-not-contents testing rule and workflow integration ([ddfc88c](https://github.com/nicsuzor/academicOps/commit/ddfc88c2c4181f53f503af8c4755fdec4f28c8d5))
- **enforcement:** design release-as-done lifecycle and retirement of agent review status ([7404c29](https://github.com/nicsuzor/academicOps/commit/7404c297dcdea28253874f6480fefec553dabb3b))
- **enforcement:** design release-as-done task lifecycle and retirement of agent review status ([562caa0](https://github.com/nicsuzor/academicOps/commit/562caa0a87d8eb0911d90c025e64f05b339c9038))
- **enforcement:** design review of premise-check handback format ([77cb7b0](https://github.com/nicsuzor/academicOps/commit/77cb7b0ea75761376691f3b9be6aa49f01578250))
- **enforcement:** design the four rule-handling and escalation fixes ([546002f](https://github.com/nicsuzor/academicOps/commit/546002f50c9797eea9f542f1ede5f8c6f91296d6))
- **enforcement:** hotfix enforcement map into concise rule-to-enforcement-kind cross-reference table ([8ca03d9](https://github.com/nicsuzor/academicOps/commit/8ca03d901adeac8f61dc8b609eb25dc17656ee32))
- **enforcement:** record decision against optimising double handback delivery ([55686fa](https://github.com/nicsuzor/academicOps/commit/55686fac806369ef35b55191336f1e9cbaf35e26))
- **enforcement:** record decision against optimising double handback delivery ([a3f8c3b](https://github.com/nicsuzor/academicOps/commit/a3f8c3bb4a19719055851f504a5a5c719bb865c0))
- **enforcement:** record dialectical review results and defect resolution ([273f89f](https://github.com/nicsuzor/academicOps/commit/273f89f313fdb1c43d24a303c01944d9fc9d0c96))
- **enforcement:** refer to principal as the user under process-not-actor and data-boundaries ([f136704](https://github.com/nicsuzor/academicOps/commit/f13670459263e369fc0006d1b5a161f402f87056))
- **enforcement:** refine release-as-done spec based on strategic review feedback ([387502a](https://github.com/nicsuzor/academicOps/commit/387502a3c14c01765fd7986246f3bd68c3741ff2))
- **enforcement:** refine rule-handling and escalation spec per strategic review ([873d4c6](https://github.com/nicsuzor/academicOps/commit/873d4c6b5401cd7ba0127e66c21eaba4a0288ca0))
- **enforcement:** refine user-scoped rules spec per review feedback ([c33ad69](https://github.com/nicsuzor/academicOps/commit/c33ad6945f3061aad261070a68cf5bfbf973f040))
- **enforcement:** remediate review findings in class spec review design ([13bf46b](https://github.com/nicsuzor/academicOps/commit/13bf46b2d16929cdcbf36ed5bb12ea99c3636a1e))
- **enforcement:** remove personal and persona provenance from double handback decision ([9b3ba69](https://github.com/nicsuzor/academicOps/commit/9b3ba69c0e79919d513956054344025475f9d769))
- **enforcement:** rewrite enforcement map to comply with revised spec schema and inclusion boundaries ([255a422](https://github.com/nicsuzor/academicOps/commit/255a4228a844571eb6a55d7703775b0215cf3a2b))
- **enforcement:** sanitize observation note id in enforcement map ([ebf9b56](https://github.com/nicsuzor/academicOps/commit/ebf9b567a9ec5ecb5ba73af5b2144a2cf1106fd6))
- **enforcement:** source rbg user rules from pkb and distinguish from cope evaluator ([a14ccab](https://github.com/nicsuzor/academicOps/commit/a14ccab649ed1742c429212c3f29014a93da6ec6))
- **enforcement:** specify enforcement map schema and closed inclusion boundary ([8011d70](https://github.com/nicsuzor/academicOps/commit/8011d7087e31b86a1b820117eec359275616b698))
- **enforcement:** specify enforcement map schema and closed inclusion boundary ([c30279b](https://github.com/nicsuzor/academicOps/commit/c30279bcc4014531294017e7209f0f5709f34bbf))
- **enforcement:** specify single source for user-scoped rules ([d1cbc55](https://github.com/nicsuzor/academicOps/commit/d1cbc5596f1948961646a887910dca4edcc74918))
- **enforcement:** strip in-spec provenance block per spec standard ([aeae92a](https://github.com/nicsuzor/academicOps/commit/aeae92a5bd6323b5cda34a420ab27e87f217b3f9))
- **enforcement:** update line pinpoints for maintain-indexes project rule ([f48d5a0](https://github.com/nicsuzor/academicOps/commit/f48d5a0aa21f672b990c4e32eee9272768e40f3b))
- **enforcement:** update line pinpoints for maintain-indexes project rule after merge ([4ea5b11](https://github.com/nicsuzor/academicOps/commit/4ea5b112915a6b6c123bed04981425a94fec2692))
- **ida:** clarify canonical token naming for client sessions vs worker containers ([dcac00d](https://github.com/nicsuzor/academicOps/commit/dcac00d42e80d838bf0a6cd12c5f459d61c96aa3))
- **observability:** add telemetry failure surfacing and session gating spec ([db054da](https://github.com/nicsuzor/academicOps/commit/db054da23133f1391947bfebf5cf5f3b9a85316c))
- **observability:** add telemetry failure surfacing and session gating spec ([05ca0a0](https://github.com/nicsuzor/academicOps/commit/05ca0a003aafbdd82bbaf7c2a2c0e9f019f40807))
- **observability:** address review feedback on telemetry failure spec ([7016403](https://github.com/nicsuzor/academicOps/commit/70164031deb326260490eba045453636569b3d3b))
- **observability:** eliminate stateful connection binding and prioritize explicit session arguments ([d5be300](https://github.com/nicsuzor/academicOps/commit/d5be300a218eef767662cb57f584ee7226b3cfd4))
- **observability:** excise historical comparisons and defect backlog from normative contract ([3c1a781](https://github.com/nicsuzor/academicOps/commit/3c1a7818d190db075b2b3f3578ed00be491dbd3f))
- **observability:** specify caller-session tracing contract for custom MCP servers ([d01657c](https://github.com/nicsuzor/academicOps/commit/d01657cb95ae17b44a474a7626246f55c64a353c))
- **observability:** specify caller-session tracing contract for custom MCP servers ([f88f878](https://github.com/nicsuzor/academicOps/commit/f88f878904740a596433d68d048faccb04f241cc))
- **observability:** specify non-rewriting client handling and option simplicity evaluation ([8b1b96f](https://github.com/nicsuzor/academicOps/commit/8b1b96f45778ab56c0b21378b85af02fa3757bdc))
- **specs:** add aggregated evidence contract flow diagram ([e861293](https://github.com/nicsuzor/academicOps/commit/e861293c9bfb188d6f7737dabac526623c3c3857))
- **specs:** add aggregated evidence contract flow diagram ([49881cb](https://github.com/nicsuzor/academicOps/commit/49881cb2aa2af406e17fbc92369b569a749d94c5))
- **specs:** add PR lifecycle specification and update enforcement map ([f070b6b](https://github.com/nicsuzor/academicOps/commit/f070b6b1e146f310e0bdaa50d093615b5666e3a3))
- **specs:** address review comments on startup core routing ([46cf3e2](https://github.com/nicsuzor/academicOps/commit/46cf3e20e1d346bfbb47286466f003d3441dbb12))
- **specs:** align reactions spec with writing-specs and process-not-actor standards ([3bc60ea](https://github.com/nicsuzor/academicOps/commit/3bc60ea7ff80a69c6c37bb72429aadcfe3853fc1))
- **specs:** consolidate current-state-only rule to single canonical carrier ([0342d4d](https://github.com/nicsuzor/academicOps/commit/0342d4d647f076be82110c11a0a692338015bfc3))
- **specs:** correct plan-view step line citations in enforcement map and spec ([5615b90](https://github.com/nicsuzor/academicOps/commit/5615b9028c2af80708d8a38041328d4db34ca7a2))
- **specs:** deduplicate reviewer-class-standard-check index entry in specs/README.md ([c626161](https://github.com/nicsuzor/academicOps/commit/c6261611a88296bc717bfa99c618fe384aaa2c26))
- **specs:** design argument-map rendering as a skill and general tools ([4ef018d](https://github.com/nicsuzor/academicOps/commit/4ef018d19728cab00c49a6370f30d1f0cae64f01))
- **specs:** design argument-map rendering as a skill and general tools ([d1fed46](https://github.com/nicsuzor/academicOps/commit/d1fed464be97c26648b9f83984504e5065088fb2))
- **specs:** design current-state-only project-local rules ([ffd2e20](https://github.com/nicsuzor/academicOps/commit/ffd2e202e298cdffe4ae11f5295626e16e398505))
- **specs:** design current-state-only project-local rules ([4893924](https://github.com/nicsuzor/academicOps/commit/4893924576b2aa11205420ebd049aef6c4945932))
- **specs:** design decision-request axiom clarification ([92cbf68](https://github.com/nicsuzor/academicOps/commit/92cbf682e2a56880ac4104eb4c47ffb364d8a370))
- **specs:** design decision-request axiom clarification ([55324f6](https://github.com/nicsuzor/academicOps/commit/55324f6d33f9ffedfb7c4f664d95aa9d83bc4258))
- **specs:** design enforcement move for ban on related sections in PKB bodies ([cd34d75](https://github.com/nicsuzor/academicOps/commit/cd34d75738758cf4164f069f96f056846b16b2e2))
- **specs:** design enforcement move for ban on related sections in PKB bodies ([7bb64a8](https://github.com/nicsuzor/academicOps/commit/7bb64a86743eed12a560e1ddb2f6ebb549327406))
- **specs:** design face-Ida triage and tracked-request workflow ([863d0fb](https://github.com/nicsuzor/academicOps/commit/863d0fb07f0326b218d7b217b1f03939850cbdcb))
- **specs:** design fault reporting via learn and user-authority task creation rules ([5a09daa](https://github.com/nicsuzor/academicOps/commit/5a09daacef1b8581908d5f3cfe9627c499f56f14))
- **specs:** design framework fix for over-engineered builds ([d05eea8](https://github.com/nicsuzor/academicOps/commit/d05eea8935e988fb2207e9937eaf102b5e637855))
- **specs:** design plan view generation for decomposition ([004c67d](https://github.com/nicsuzor/academicOps/commit/004c67d7e50548ed125b7d779a02f64f77338130))
- **specs:** design plan view generation for decomposition ([84165c5](https://github.com/nicsuzor/academicOps/commit/84165c52246d50fb70a44671cb1f01b5dea9de24))
- **specs:** design proportionate PR review before user approval ([30b4e0b](https://github.com/nicsuzor/academicOps/commit/30b4e0b861dce3d7f9a0331d27749ed4070cc3c0))
- **specs:** design removal of volunteered compliance consequences ([ae0f57d](https://github.com/nicsuzor/academicOps/commit/ae0f57dcf525995c80c9a4c2f199cc7ef9edeef0))
- **specs:** design removal of volunteered compliance consequences ([0b09090](https://github.com/nicsuzor/academicOps/commit/0b09090e6b896af174b706bea42821cb37c74c4e))
- **specs:** design single rule for when a checker reads a source ([321e05b](https://github.com/nicsuzor/academicOps/commit/321e05b6c1feb0799e6ff09e29eb1840c3e6c941))
- **specs:** design single rule for when a checker reads a source ([b66e8a8](https://github.com/nicsuzor/academicOps/commit/b66e8a864c9164f8ecc174d5ae2fdaf2ed325500))
- **specs:** design startup file routing to CORE.md and clean agent definitions ([a8cb4dd](https://github.com/nicsuzor/academicOps/commit/a8cb4ddcc0b14b7b2f87b7253605bf8b930780a2))
- **specs:** design startup file routing to CORE.md and clean agent definitions ([798bb59](https://github.com/nicsuzor/academicOps/commit/798bb59eabc8c85e0020a1063a966dd7680e89d5))
- **specs:** design Telegram reaction handling and shared legend ([6b4b37e](https://github.com/nicsuzor/academicOps/commit/6b4b37ea4488fab464e15fe75d8534b2ac15c972))
- **specs:** refine argument-map rendering spec to standard and update enforcement map ([d96506f](https://github.com/nicsuzor/academicOps/commit/d96506fe7597dfadf342f5c2cb7f3f38f09237b1))
- **specs:** refine BC-5 build criteria per compliance review ([2524cf4](https://github.com/nicsuzor/academicOps/commit/2524cf47bd28b491d466f17a36d4fc8f05e009b2))
- **specs:** refine design spec and index registration per review feedback ([a735168](https://github.com/nicsuzor/academicOps/commit/a7351682793deb2b34a6e5cb99ba65d64734ae31))
- **specs:** refine evidence contract per review feedback ([eac3ffc](https://github.com/nicsuzor/academicOps/commit/eac3ffcfc61850fccf599cfc8a38097895c2f9fa))
- **specs:** refine menu-proposal design with dynamic sync and spec genre standards ([6a7dfef](https://github.com/nicsuzor/academicOps/commit/6a7dfeffc42c15643024fd5e5f4bdc9cb9d5989f))
- **specs:** refine menu-proposal specification to align with genre standards and API invariants ([38eab2c](https://github.com/nicsuzor/academicOps/commit/38eab2cb7f99803aff8dac8f869cc373679817a7))
- **specs:** refine plan view specification per review feedback ([436f148](https://github.com/nicsuzor/academicOps/commit/436f148c3eb1d3a02a80150ea442f1890c0aef58))
- **specs:** refine specification per writing-specs genre standard ([2656413](https://github.com/nicsuzor/academicOps/commit/2656413f230ce2797c0ebca36d08f78e428bdb48))
- **specs:** refine startup core routing spec per review ([2af7677](https://github.com/nicsuzor/academicOps/commit/2af76779059f27247bcc3888d1504e64bc21ab40))
- **specs:** remove startup core routing from enforcement map per review ([9b10296](https://github.com/nicsuzor/academicOps/commit/9b10296a91f04f4bdfaeb42077924e8c44c29ce6))
- **specs:** remove supervisor tick references and migration logs from specs ([9fd941d](https://github.com/nicsuzor/academicOps/commit/9fd941d9b09e8c4a1c6f387a96dff4404a947408))
- **specs:** resolve merge conflicts and align menu-proposal design with release/v1.0-rc0 ([50756b5](https://github.com/nicsuzor/academicOps/commit/50756b58471716dfab14fa8aae44b84b7f0e8480))
- **specs:** restore ida_session and IDA_BRIDGE_TOKEN names in mini app dashboard spec ([bc4c6d6](https://github.com/nicsuzor/academicOps/commit/bc4c6d61bec4160c01ef8ff747388dfeefe204d2))
- **specs:** restore ida_session and IDA_BRIDGE_TOKEN names in mini app dashboard spec ([291214f](https://github.com/nicsuzor/academicOps/commit/291214f6643a9b051cc0d99d7ba03244a7ae7eb2))
- **specs:** specify polecat completion reporting, non-PR QA child rule, and dashboard event waking ([bb9cd89](https://github.com/nicsuzor/academicOps/commit/bb9cd89d7986656ee33a2630e2e374d49a6d72a7))
- **specs:** specify telegram menu-proposal skill and build acceptance criteria ([bcc3808](https://github.com/nicsuzor/academicOps/commit/bcc380805975fa50819d484435823ef317bb07d9))
- **specs:** trim enforcement map extract to satisfy concision invariant ([d7422b2](https://github.com/nicsuzor/academicOps/commit/d7422b2664fb532733ce5b19d63269fb58f27e34))
- **telegram:** address review findings on shunt handover spec ([faf95bc](https://github.com/nicsuzor/academicOps/commit/faf95bc378ddaa66c9126b7b5c537e26214a5cb7))
- **telegram:** replace personal name with generic role in reply-button-layout spec ([c69effa](https://github.com/nicsuzor/academicOps/commit/c69effa002b94e9653b54f1d61e7ed0477fc6fdc))
- **telegram:** specify multi-instance discovery and bidirectional action routing for overwhelm dashboard ([f6216f2](https://github.com/nicsuzor/academicOps/commit/f6216f2a34fa84ff607e8cea320201c3ffc9b35f))
- **telegram:** specify multi-instance discovery and bidirectional action routing for overwhelm dashboard ([eafc693](https://github.com/nicsuzor/academicOps/commit/eafc693539254928d41b66b1d70108be2be37f15))
- **telegram:** specify single-command shunt conversation handover ([f246019](https://github.com/nicsuzor/academicOps/commit/f2460195762afc90493b471ae7d99e88b76393db))
- **telegram:** specify single-command shunt conversation handover ([cd9bdba](https://github.com/nicsuzor/academicOps/commit/cd9bdba80aa4b62e6519d4deda3c15a23009960d))
- **telegram:** specify unified pending decisions and owed items view ([9e61a14](https://github.com/nicsuzor/academicOps/commit/9e61a14eabbc3aa834267780c0dc76a3cb3c5f49))
- **telegram:** specify unified pending decisions and owed items view ([f45b9cd](https://github.com/nicsuzor/academicOps/commit/f45b9cd097799f68a7b48a29307d0823b3a58e58))

### CI/CD

- publish every release, candidates included, to main ([2512e14](https://github.com/nicsuzor/academicOps/commit/2512e14697002c3fd7683a1a684afbc37fa771f6))
- publish every release, candidates included, to main ([79387fe](https://github.com/nicsuzor/academicOps/commit/79387fe44741e31b9d9e3b6b135e9d8cfb796102))
- reinstate auto-retargeting of PRs from main to dev ([2b99090](https://github.com/nicsuzor/academicOps/commit/2b9909086dd44f1eb39e9da84b27be6d32646216))
- run the main publish script from the workflow's own commit ([002d22a](https://github.com/nicsuzor/academicOps/commit/002d22ae938d83587bdf8e0fe6b30341954c856c))
- run the main publish script from the workflow's own commit ([da2c59b](https://github.com/nicsuzor/academicOps/commit/da2c59b112e5f24374a9034e20414075687c15d4))

### Miscellaneous

- eliminate duplicate release-as entry in release-please config ([332269a](https://github.com/nicsuzor/academicOps/commit/332269a27fd806635258f9b25bd2913ada418b7e))
- **main:** release 0.10.26 ([57c46e1](https://github.com/nicsuzor/academicOps/commit/57c46e12111ecb2f5bffc8bffca2f8a1197e9082))
- **main:** release 0.10.26 ([ce879d8](https://github.com/nicsuzor/academicOps/commit/ce879d8c9a7f08e72f9bb2a7cdc943db91a7aaa7))
- merge release/v1.0-rc0 into polecat/aops_b88a7d46 ([8700efd](https://github.com/nicsuzor/academicOps/commit/8700efd6a55272016c3a15de03244e8434c38e58))
- merge release/v1.0-rc0 into PR branch ([7934b75](https://github.com/nicsuzor/academicOps/commit/7934b75d8cfdc1f0c0596743dbf59522f8c54a39))
- merge release/v1.0-rc0 into PR branch ([de433db](https://github.com/nicsuzor/academicOps/commit/de433db1b38d38c0541046238c20e987ca12e30b))
- merge release/v1.0-rc0 into PR branch ([c0f369f](https://github.com/nicsuzor/academicOps/commit/c0f369f68df8bdcf652a9d3d0deebf6820f97224))
- merge release/v1.0-rc0 into PR branch ([51926b2](https://github.com/nicsuzor/academicOps/commit/51926b242867a5ff84bb4df25ab4dd8cf9e82350))
- pin next release-please version to 1.0.0 ([e94a8ec](https://github.com/nicsuzor/academicOps/commit/e94a8ecc2c0633485f4250494a0753a035bb6d28))
- pin next release-please version to 1.0.0 ([dfcb554](https://github.com/nicsuzor/academicOps/commit/dfcb554996a008193ea31c3857b977804629a335))
- publish v0.10.26+g18f3fdcd distribution to main [skip ci] ([1a0e85f](https://github.com/nicsuzor/academicOps/commit/1a0e85f9e8b06191bdb6ac1aa14413049939649b))
- publish v0.10.26+g378fc3d3 distribution to main [skip ci] ([70efe33](https://github.com/nicsuzor/academicOps/commit/70efe33567c58eff101a08571717298f1f8f327b))
- publish v0.10.26+g57c46e12 distribution to main [skip ci] ([649b7c2](https://github.com/nicsuzor/academicOps/commit/649b7c22e3a4745da7f588d54a5dbca8992964fa))
- publish v0.10.26+g775cc579 distribution to main [skip ci] ([c9004c9](https://github.com/nicsuzor/academicOps/commit/c9004c93afd70254fefffb2dbb6f344dd87a7b91))
- publish v0.10.26+gc988028e distribution to main [skip ci] ([edf74ed](https://github.com/nicsuzor/academicOps/commit/edf74edd3dfc55730ad0ee9dce702602d7458a1c))
- publish v0.10.26+geafb50e2 distribution to main [skip ci] ([41a92c3](https://github.com/nicsuzor/academicOps/commit/41a92c3ec634a2ca1d51047d96d3ef056a3b9e52))
- publish v1.0-rc14 distribution to main [skip ci] ([76f7386](https://github.com/nicsuzor/academicOps/commit/76f73867af08a9db69101c6065d09f1e903de027))
- publish v1.0-rc15 distribution to main [skip ci] ([bd8dfd1](https://github.com/nicsuzor/academicOps/commit/bd8dfd1f463179db80d0d71ffefc35ade548b540))
- publish v1.0-rc16 distribution to main [skip ci] ([22a4e46](https://github.com/nicsuzor/academicOps/commit/22a4e466ac352d09f636273685845a312ee07a15))
- publish v1.0-rc17 distribution to main [skip ci] ([102a3be](https://github.com/nicsuzor/academicOps/commit/102a3bea8124bca7d3ca362c4b2d33839119d548))
- publish v1.0-rc18 distribution to main [skip ci] ([1514f43](https://github.com/nicsuzor/academicOps/commit/1514f43fa152740b04e129b3166a4c4b07e90b0f))
- **release/v1.0-rc0:** release 0.10.26 ([cecc4a2](https://github.com/nicsuzor/academicOps/commit/cecc4a2ee15d2770308c08ffb28f3c49ce52ee6c))
- **release/v1.0-rc0:** release 0.10.26 ([cf32fe4](https://github.com/nicsuzor/academicOps/commit/cf32fe42f1df6f214a7ab3d5e5ca16d2fb9c11cf))
- update uv.lock for release ([c46d5b9](https://github.com/nicsuzor/academicOps/commit/c46d5b93450bcc771a259e2aa6385a5a1f97dbb2))
- **workflow-library:** require pricers to inspect node links in wf-price-targets ([66dfa1e](https://github.com/nicsuzor/academicOps/commit/66dfa1e16d1713ff80e2bf28e6e08ac3663005eb))
- **workflow-library:** require pricers to inspect node links in wf-price-targets ([c15a797](https://github.com/nicsuzor/academicOps/commit/c15a7975f593c5139002d9489561ad02e16fbd29))

## [0.10.26](https://github.com/nicsuzor/academicOps/compare/v0.10.25...v0.10.26) (2026-10-27)

### Features

- add .copier-answers.yml.jinja ([e7e43a1](https://github.com/nicsuzor/academicOps/commit/e7e43a1a5d7fad9b8bde2242ac4c3b5267c7a0c2))
- add root copier.yaml with _subdirectory ([52aeb91](https://github.com/nicsuzor/academicOps/commit/52aeb91a11628fc2b91fbefb75c0a31a13f20175))
- **axioms:** add universal axiom that explanations are not reasons ([2e9e63d](https://github.com/nicsuzor/academicOps/commit/2e9e63db20fbd06c630241611ca4f0fb51b63e50))
- **axioms:** add universal axiom that explanations are not reasons ([801d270](https://github.com/nicsuzor/academicOps/commit/801d2702d625c252c077de04469c154887db2bfc))
- **axioms:** update data-boundaries axiom for published text and repo visibility ([4823111](https://github.com/nicsuzor/academicOps/commit/4823111ca2661f27dd20ff39440dec25e28b9206))
- **ci:** implement three-tier PR risk taxonomy and QA merge authority ([#2984](https://github.com/nicsuzor/academicOps/issues/2984)) ([e39a2df](https://github.com/nicsuzor/academicOps/commit/e39a2df4be8aea5eec18e3afa86b01ed6f66415c))
- **ci:** publish rc tags as pre-releases only without writing to main ([7cf3657](https://github.com/nicsuzor/academicOps/commit/7cf365791438a7513322897a78030cc808489c81))
- **ci:** publish rc tags as pre-releases only without writing to main ([ae82f51](https://github.com/nicsuzor/academicOps/commit/ae82f51a762560a1153f069f210da59e8ccc6338))
- **daily-note:** require current verification timestamps on escalated items in reconcile ([#3106](https://github.com/nicsuzor/academicOps/issues/3106)) ([56a3f6c](https://github.com/nicsuzor/academicOps/commit/56a3f6c26d4f45521ac090836bfc05eb654f608f))
- **daily:** add daily note enrichment, verbatim request elevation, and dense prompt trawling workflows ([dc297e8](https://github.com/nicsuzor/academicOps/commit/dc297e86a4a5d96056467c801e3518bb58fb36e9))
- **daily:** add daily note enrichment, verbatim request elevation, and dense prompt trawling workflows ([191e7fd](https://github.com/nicsuzor/academicOps/commit/191e7fd504a76ad456676569c4db91d23077815b))
- **decompose:** hold objective altitude, read PKB first, stop at first unknown ([6d38e7e](https://github.com/nicsuzor/academicOps/commit/6d38e7e18610bef3d2af05cd47883505ee3a4d34))
- **decompose:** hold objective altitude, read PKB first, stop at first unknown ([54cfa62](https://github.com/nicsuzor/academicOps/commit/54cfa62cd3f3d36e4d92910f3b1ea03fd840f02b))
- **dispatch:** use polecat-mcp completion events instead of polling or timers ([2896eb3](https://github.com/nicsuzor/academicOps/commit/2896eb31f638b4183d4a2b99b818574e323567db))
- **dispatch:** use polecat-mcp completion events instead of polling or timers ([92b2c80](https://github.com/nicsuzor/academicOps/commit/92b2c809d5a03a5147f57008bc2789d3dd1ad257))
- **enforcement:** require enforcement-pyramid pass before any behaviour-shaping change ([a4ddd91](https://github.com/nicsuzor/academicOps/commit/a4ddd91520a9d54b702000a32133156a8d77856a))
- **enforcement:** require enforcement-pyramid pass before any behaviour-shaping change ([ccef81e](https://github.com/nicsuzor/academicOps/commit/ccef81e38af0b4b0f1b0243e7187135d2ca0df8b))
- **hooks:** launch hooks via uv run python and bundle pyproject.toml ([c6c7a32](https://github.com/nicsuzor/academicOps/commit/c6c7a32f2f132d58bbc46775338d0c224e1bd70b))
- **hooks:** launch hooks via uv run python and bundle pyproject.toml ([d49245e](https://github.com/nicsuzor/academicOps/commit/d49245e08d14c755cbc227af0787abc8c97cbeff))
- **ida-telegram:** add list origin fields and close route for Mini App questions ([40bf1cc](https://github.com/nicsuzor/academicOps/commit/40bf1cc496f8fef9b817d92678c1c470ae9a2a95))
- **ida-telegram:** add list origin fields and close route for Mini App questions ([51a0e1d](https://github.com/nicsuzor/academicOps/commit/51a0e1d5cf0d881123856b7647df84ba17abc807))
- **ida-telegram:** add logic-check and explain buttons to Ida's Telegram messages ([04a5533](https://github.com/nicsuzor/academicOps/commit/04a553382b42a110d6c262325b90fbdfc9f7cf17))
- **ida-telegram:** add logic-check and explain buttons to Ida's Telegram messages ([ae411ad](https://github.com/nicsuzor/academicOps/commit/ae411ad75ff1cf1d6472ef707ea46d1a89d4dae0))
- **ida-telegram:** add Mini-App-only questions and details button ([b8fa7d2](https://github.com/nicsuzor/academicOps/commit/b8fa7d2d41ca2327bdd79f474f3b189e35b8031c))
- **ida-telegram:** add Mini-App-only questions and details button ([6a476a9](https://github.com/nicsuzor/academicOps/commit/6a476a92b3804110a4b1b5a49b5730537f09304e))
- **ida-telegram:** default reply feedback parameter to false ([95f671c](https://github.com/nicsuzor/academicOps/commit/95f671c7da955406de5df1d57d81c18d25351bce))
- **ida-telegram:** default reply feedback parameter to false ([82e659e](https://github.com/nicsuzor/academicOps/commit/82e659edd8cb7f81ec45c53737468963acbda25f))
- **ida-telegram:** give each Telegram persona its own command menu ([aa9b867](https://github.com/nicsuzor/academicOps/commit/aa9b8679c9220aa431f781780c380ba710e0938e))
- **ida-telegram:** register persona-specific command menus and support bare execution ([d79ba4f](https://github.com/nicsuzor/academicOps/commit/d79ba4fce6b085444c79887939852f3a57633ce0))
- **ida-telegram:** remove answered questions from Mini App outstanding list ([8500a3f](https://github.com/nicsuzor/academicOps/commit/8500a3f58610c0ba5da16fe78337eab955f7d037))
- **ida-telegram:** remove answered questions from Mini App outstanding list ([1048cd7](https://github.com/nicsuzor/academicOps/commit/1048cd7efc6f0b865742e45ebc4eafe09606b584))
- **ida-telegram:** show recommendation and context on Mini App decisions ([9c99d77](https://github.com/nicsuzor/academicOps/commit/9c99d77f3438ce65b41d450d758f56be97512dc0))
- **ida-telegram:** show recommendation and context on Mini App decisions ([bf30c9b](https://github.com/nicsuzor/academicOps/commit/bf30c9bf33c05c8c6e24a8bf625c936440aa4f48))
- **ida:** add proportionality check to Pauli queuing and Ida requests ([5f724a0](https://github.com/nicsuzor/academicOps/commit/5f724a0ee48e5fc6fa3f694e7c4d32013c78c859))
- **ida:** add proportionality check to Pauli queuing and Ida requests ([14f6d37](https://github.com/nicsuzor/academicOps/commit/14f6d3716443d62098f8b074fd987699ad47793b))
- **ida:** add proportionality check to Pauli queuing and Ida requests ([53bb859](https://github.com/nicsuzor/academicOps/commit/53bb8594e7263f1d4b7e1d1f99803580e5015d46))
- **ida:** add proportionality check to Pauli queuing and Ida requests ([b129ca1](https://github.com/nicsuzor/academicOps/commit/b129ca1223754aef0285c1e8d18e20b2a83defad))
- **ida:** allow generic Ida internal subagents and in-session peers ([c2764dd](https://github.com/nicsuzor/academicOps/commit/c2764dd38c1d1327e25f706c0dbeb5a4cbf880b0))
- **ida:** allow generic Ida internal subagents and in-session peers ([26c73b1](https://github.com/nicsuzor/academicOps/commit/26c73b1de48f77d1668b09d3eb4a955113566eae))
- **ida:** consolidate decide-or-escalate rule into CORE.md and enforce instruction modularity ([ea40b3b](https://github.com/nicsuzor/academicOps/commit/ea40b3bace59358015e279793fec536283de2a42))
- **ida:** consolidate decide-or-escalate rule into CORE.md and enforce instruction modularity ([623e052](https://github.com/nicsuzor/academicOps/commit/623e052a941560bedac2b2be056ddfadb9227954))
- **ida:** consolidate strategic persona and skills ([e3879b9](https://github.com/nicsuzor/academicOps/commit/e3879b9fdd862fbbaf376d9fb28b3b2183f5f547))
- **ida:** consolidate strategic persona and skills ([41208c8](https://github.com/nicsuzor/academicOps/commit/41208c804f2773a3dfe572d058a3675ec657266e))
- **ida:** gate peer messages on parsed Argdown argument ([7e388f4](https://github.com/nicsuzor/academicOps/commit/7e388f45e09ac80f99eb54e8e457bd5750b1a039))
- **ida:** gate peer messages on parsed Argdown argument ([ad1ac6b](https://github.com/nicsuzor/academicOps/commit/ad1ac6b77f2c662fabd1ae4f03301463995679e9))
- **ida:** integrate review feedback on agent personas, unified verdicts, and review boundaries ([bddd0ee](https://github.com/nicsuzor/academicOps/commit/bddd0eefed9e609c81a69dd852fc1a34c0b46903))
- **ida:** make PKB curation Pauli's first priority ([c2cf1de](https://github.com/nicsuzor/academicOps/commit/c2cf1de7d36126617cf554235a9a293c2720b9c2))
- **ida:** make PKB curation Pauli's first priority ([f056ced](https://github.com/nicsuzor/academicOps/commit/f056cedb7b89ec809aa23a1760436705520768a8))
- **ida:** move source-of-record check to relay and dispatch ([2407107](https://github.com/nicsuzor/academicOps/commit/24071072fa5257b8c5f09fab6f70bfeaaa78233d))
- **ida:** move source-of-record check to relay and dispatch ([726daef](https://github.com/nicsuzor/academicOps/commit/726daef954d7095774aa4f32ea1f631f55d7c4d2))
- **ida:** prompt hydration whole prompts, filler gating, and session attribution ([4c80805](https://github.com/nicsuzor/academicOps/commit/4c80805f5c14db5c8e41720d87d13d3bfc0816b6))
- **ida:** prompt hydration whole prompts, filler gating, and session attribution ([d47056c](https://github.com/nicsuzor/academicOps/commit/d47056caae16e1f3a73994c3a540e65c15a9bae6))
- **ida:** refine dialectical review roles, supervisor proportionality, and Pauli PKB guidance ([d172260](https://github.com/nicsuzor/academicOps/commit/d17226017f399544e5362b89218217f8e034eb29))
- **ida:** refine dialectical review roles, supervisor proportionality, and Pauli PKB guidance ([6630f4f](https://github.com/nicsuzor/academicOps/commit/6630f4f095c1026813681ff481dc5f94754b25f0))
- **ida:** replace argdown cli pre-sanitisation with tolerant native parser ([e230099](https://github.com/nicsuzor/academicOps/commit/e230099775d1799359eb010c599dd0c8df545a31))
- **ida:** report exact defects and actionable remediation on argdown block refusals ([de73ae8](https://github.com/nicsuzor/academicOps/commit/de73ae8061536336a2aa81b9a5eb467f738726e2))
- **ida:** report exact defects and remediation guidance on argdown refusals ([15f0d47](https://github.com/nicsuzor/academicOps/commit/15f0d479147c21b19b70f086d788d8cb158e3241))
- **ida:** replace argdown cli pre-sanitisation with tolerant native parser ([e230099](https://github.com/nicsuzor/academicOps/commit/e230099775d1799359eb010c599dd0c8df545a31))
- **ida:** report-argument standard, Level B recorder, gate and telemetry ([#2975](https://github.com/nicsuzor/academicOps/issues/2975)) ([87e8375](https://github.com/nicsuzor/academicOps/commit/87e83757af57d89d91c629c7df52003ae1601c6a))
- **ida:** separate dispatch from capture in agent definitions ([4c5631e](https://github.com/nicsuzor/academicOps/commit/4c5631ed3800c2c18bd16c619247edb52038db70))
- **ida:** separate dispatch from capture in agent definitions ([be9ea08](https://github.com/nicsuzor/academicOps/commit/be9ea0892198c291cc4148f0a27b808e586827f4))
- **ida:** split multi-conclusion Telegram messages into one per conclusion ([0381cbb](https://github.com/nicsuzor/academicOps/commit/0381cbb7d02b2fb08badf16f40c41e554855b8ca))
- **ida:** split multi-conclusion Telegram messages into one per conclusion ([74d7936](https://github.com/nicsuzor/academicOps/commit/74d793601c0d88fe1a6160321a37debd166ee6df))
- **install:** clean-plugins on install-dev and switch make install to catalog release ([#3047](https://github.com/nicsuzor/academicOps/issues/3047)) ([27df5c7](https://github.com/nicsuzor/academicOps/commit/27df5c7102f5ccd28ac927ec050ae1e2f120f5ef))
- **instruction-text:** restate user words by meaning ([#3076](https://github.com/nicsuzor/academicOps/issues/3076) onto v1.0 rc line) ([9fbffbd](https://github.com/nicsuzor/academicOps/commit/9fbffbd404fac53e16a91934c9089dd8423120b2))
- **instruction-text:** restate user words by meaning and distinctions, not verbatim ([d5a9dd0](https://github.com/nicsuzor/academicOps/commit/d5a9dd035c956773b4e84dfbe9d4e2a81998aa8d))
- **instruction-text:** restate user words by meaning and distinctions, not verbatim ([2393963](https://github.com/nicsuzor/academicOps/commit/239396321f4571f41e45239d428b89307721ab94))
- **instruction-text:** restate user words by meaning and distinctions, not verbatim ([20cd633](https://github.com/nicsuzor/academicOps/commit/20cd6336b1a515d039c58071a26cfff17b602528))
- **instructions:** refuse unfitting directions, require verdict on upward relay, fix learn ([5777725](https://github.com/nicsuzor/academicOps/commit/5777725e39c970e5c74eca3eaa8739a731dc5d82))
- **instructions:** refuse unfitting directions, require verdict on upward relay, fix learn ([9c3160b](https://github.com/nicsuzor/academicOps/commit/9c3160b70d7f8c916c951b1e47b4de226adcf115))
- **learn:** file one issue for handled failures, two when unhandled ([2173646](https://github.com/nicsuzor/academicOps/commit/21736466ad219725d8a20dc81a6216ccfa430296))
- **learn:** file one issue for handled failures, two when unhandled ([42c5619](https://github.com/nicsuzor/academicOps/commit/42c5619f701319cceb1064eba4d412b7fddf08a6))
- **learn:** summarise evidence into bump comments on existing issues ([2a8b22e](https://github.com/nicsuzor/academicOps/commit/2a8b22e755fd48bc7558c8226c78887518fad717))
- **learn:** summarise evidence into bump comments on existing issues ([f2492b8](https://github.com/nicsuzor/academicOps/commit/f2492b82df1c091d552d52a622e0daa02b2d096d))
- **new-project:** add markdownlint-cli2 configuration and rules to project stubs ([1b4f17a](https://github.com/nicsuzor/academicOps/commit/1b4f17a5de7734036ac6c6051a7ec178f7cbc1a5))
- **new-project:** add markdownlint-cli2 configuration and rules to project stubs ([33a0483](https://github.com/nicsuzor/academicOps/commit/33a0483310111524d806d1f169e6c41f364c5af0))
- **observability:** align session ID and conversation ID terminology and hook resolution ([cc35d65](https://github.com/nicsuzor/academicOps/commit/cc35d6501b1d4cdc5eda823892262f1a97ef4ef5))
- **observability:** align session ID and conversation ID terminology and hook resolution ([d8aabd4](https://github.com/nicsuzor/academicOps/commit/d8aabd4d58728741a735f118049b5536d2c8f801))
- **new-project:** add markdownlint-cli2 configuration and rules to project stubs ([1b4f17a](https://github.com/nicsuzor/academicOps/commit/1b4f17a5de7734036ac6c6051a7ec178f7cbc1a5))
- **new-project:** add markdownlint-cli2 configuration and rules to project stubs ([33a0483](https://github.com/nicsuzor/academicOps/commit/33a0483310111524d806d1f169e6c41f364c5af0))
- **premise-check:** qualify premise-check so a PKB node is not authority ([b3f0fc1](https://github.com/nicsuzor/academicOps/commit/b3f0fc12807f41e33e5bf561eedfd5b05e1b3f36))
- **premise-check:** qualify premise-check so a PKB node is not authority ([647f7ac](https://github.com/nicsuzor/academicOps/commit/647f7acfe122d860e0c22693b7e422b68c03e85d))
- **rbg:** review complete published surface against repo visibility ([9a7759e](https://github.com/nicsuzor/academicOps/commit/9a7759e131b5b9132fae7e4a4181a643d2af1f8f))
- **reify:** reconcile task word limit with inlined composite steps ([defbe56](https://github.com/nicsuzor/academicOps/commit/defbe563108d525c36855462a55f192fa7835bbe))
- **reify:** reconcile task word limit with inlined composite steps ([84308fd](https://github.com/nicsuzor/academicOps/commit/84308fd2f388e7edb000fbbde1fdb393a5219b20))
- **release:** make main the built release branch and discontinue aops mirror ([b9d6014](https://github.com/nicsuzor/academicOps/commit/b9d6014e725d0fc40c6cf1722f3f04340bf963e9))
- **release:** make main the built release branch and discontinue aops mirror ([6074c60](https://github.com/nicsuzor/academicOps/commit/6074c60890a67a79201f4b75bd11486c7d194f6c))
- **release:** publish rc builds as GitHub pre-releases and document release contracts ([7abb47b](https://github.com/nicsuzor/academicOps/commit/7abb47bd2dfb273dd4a9a452976ec0dec1efffbd))
- **release:** publish rc builds as GitHub pre-releases and document release contracts ([d1783b5](https://github.com/nicsuzor/academicOps/commit/d1783b5116850721d52490a5fe09d6976a108b23))
- **release:** reject unparseable Python package versions before tagging or publishing ([#3061](https://github.com/nicsuzor/academicOps/issues/3061)) ([0f3a528](https://github.com/nicsuzor/academicOps/commit/0f3a528f886ab3c163df32911d2a131eae8c39c9))
- **research-pipeline:** build research pipeline template and integrity layer ([a42c0e7](https://github.com/nicsuzor/academicOps/commit/a42c0e72d7e02ef3bfa72392e874bd518c53c31f))
- **research-pipeline:** build research pipeline template and integrity layer ([6983132](https://github.com/nicsuzor/academicOps/commit/6983132d039c92f79b97478de986826bbb6784c1))
- **review:** brief all three reviewers from one shared workflow ([441af88](https://github.com/nicsuzor/academicOps/commit/441af885d08a79f542339096471ad00327bf1934))
- **review:** brief all three reviewers from one shared workflow ([117fea0](https://github.com/nicsuzor/academicOps/commit/117fea05661eea1589b1699f6c89dc9eae40ae6a))
- **review:** match standards to artifact genre, gate primary-material audits by risk, and enforce warrant/authority checks ([8964f33](https://github.com/nicsuzor/academicOps/commit/8964f332afa271fab56f6f9844c77305b3445c58))
- **review:** refine review lane boundaries, Gate 0 early stopping, and PKB batch projection ([bcac7bc](https://github.com/nicsuzor/academicOps/commit/bcac7bc6c0524e2803ed0247a8e2dbcef0cc457b))
- **review:** refine review lane boundaries, Gate 0 early stopping, and PKB batch projection ([4cb97c5](https://github.com/nicsuzor/academicOps/commit/4cb97c524357c98569346413e30429e4152b1617))
- **review:** separate three review roles into modular workflow chunks ([5b45e7e](https://github.com/nicsuzor/academicOps/commit/5b45e7e600ac50ff940c4458050a9af6b46dc855))
- **review:** separate three review roles into modular workflow chunks ([ce2cee8](https://github.com/nicsuzor/academicOps/commit/ce2cee8c111ab189836836acbc768f3a5846ebd1))
- **routing:** route questions directly and pipeline for code changes only ([f3eac4c](https://github.com/nicsuzor/academicOps/commit/f3eac4c5cd499fc1ff3f3c1fc394b8f230042f02))
- **routing:** route questions directly and pipeline for code changes only ([80b6d44](https://github.com/nicsuzor/academicOps/commit/80b6d44fd25c7bab6d89bfa7fdfdadd2594f32bd))
- **session-trace:** read Phoenix URL and project from PHOENIX_MCP_URL and PHOENIX_MCP_PROJECT ([1d21ef0](https://github.com/nicsuzor/academicOps/commit/1d21ef0c63c4ced16fdb1bce662b4593243d30cb))
- **session-trace:** read Phoenix URL and project from PHOENIX_MCP_URL and PHOENIX_MCP_PROJECT ([763f88c](https://github.com/nicsuzor/academicOps/commit/763f88c870dd3010c163b7f00a6acf6d9c568f19))
- **session-trace:** unify transcript durability and multi-harness instructions ([94d7e5a](https://github.com/nicsuzor/academicOps/commit/94d7e5a2b3573fd3ab63c4c98b687089dd15de90))
- **session-trace:** unify transcript durability and multi-harness instructions ([846ca54](https://github.com/nicsuzor/academicOps/commit/846ca54dab0fd9d18021fe11007873b0d65c9545))
- **skills:** tighten logical sufficiency, inference bars, and durable PKB deliverables ([836d05f](https://github.com/nicsuzor/academicOps/commit/836d05f70c433b35732387a028d32b11573452f9))
- **skills:** tighten logical sufficiency, inference bars, and durable PKB deliverables ([66f5848](https://github.com/nicsuzor/academicOps/commit/66f58485a6bdb2f1450877e31995da0e351c5b5a))
- **strategic-review:** pass published surface and repo visibility to reviewers ([b04a822](https://github.com/nicsuzor/academicOps/commit/b04a8226e15c873c0e9697643c8e0e17587bc5fd))
- take follow-up task decisions out of workers; failed releases go to reconcile ([#3110](https://github.com/nicsuzor/academicOps/issues/3110)) ([8875b9f](https://github.com/nicsuzor/academicOps/commit/8875b9fe5c93ba0bdac28da5bb0c48065e2b0be2))
- **telemetry:** extract tool.summary span attribute and require toolSummary on portal codemode calls ([9890ba0](https://github.com/nicsuzor/academicOps/commit/9890ba002e034d0fb79270a4664b15ece4910e94))
- **telemetry:** extract tool.summary span attribute and require toolSummary on portal codemode calls ([22dace1](https://github.com/nicsuzor/academicOps/commit/22dace1de8362db813f7c6341d65d88d41b750f1))
- **tracer:** restore token counts on hook tracer LLM spans ([fceba7b](https://github.com/nicsuzor/academicOps/commit/fceba7be64751678ad9ed64d9a04734620d89874))
- **tracer:** restore token counts on hook tracer LLM spans ([325e9f3](https://github.com/nicsuzor/academicOps/commit/325e9f32581824429cbf21ba5a2625291a205a80))
- **workflow-library:** carry review-fix subtask rule into built-in templates ([a2e30b8](https://github.com/nicsuzor/academicOps/commit/a2e30b81964a10e4854fdadb027ab0232d53bae7))
- **workflow-library:** carry review-fix subtask rule into built-in templates ([d9443a0](https://github.com/nicsuzor/academicOps/commit/d9443a0d3dc424901d51d6727845e906509aa73a))
- **workflow-library:** wf-keep-analysis-data -- keep intermediate data of long-running analyses temporarily when costly to collect ([29cddbd](https://github.com/nicsuzor/academicOps/commit/29cddbd1b252023a26f2e40fcd40317888cac142))
- **workflow-library:** wf-keep-analysis-data for long-running analyses ([88cf67f](https://github.com/nicsuzor/academicOps/commit/88cf67fcdcc6688960c7cb9ee2f1d7c79f5990e5))
- **workflows:** modularize e2e certification and emphasize live trace evaluation ([a1bee25](https://github.com/nicsuzor/academicOps/commit/a1bee25918f6ba21b9969772dfe870400d27ae36))

### Bug Fixes

- **ci:** scope concurrency groups with github.workflow ([590f516](https://github.com/nicsuzor/academicOps/commit/590f51612e23b00617a2b33803ad9b0fea7a30b6))
- **ci:** scope concurrency groups with github.workflow to prevent cross-workflow cancellation ([be98aa4](https://github.com/nicsuzor/academicOps/commit/be98aa47e32bf6f0e12173469a6b10e228825068))
- **ci:** trigger Type Check on release lines and isolate built distributions ([94b64c1](https://github.com/nicsuzor/academicOps/commit/94b64c1ca7155692d1df712a4651fbf0a6e10c5c))
- **ci:** trigger Type Check on release lines and isolate built distributions ([3c796dd](https://github.com/nicsuzor/academicOps/commit/3c796ddd788768f7ebcb7953d30a8a1562083c1f))
- **core:** remove error swallowing and silent fallbacks across academicOps ([2cd399d](https://github.com/nicsuzor/academicOps/commit/2cd399de6494b7e17d6f326b543dd56019e391d2))
- **core:** remove error swallowing and silent fallbacks across academicOps ([bdce073](https://github.com/nicsuzor/academicOps/commit/bdce0732b319d8d2fc7f592049690e8b3c6158ea))
- **daily:** update daily note workflow and template per approved design ([e9cca28](https://github.com/nicsuzor/academicOps/commit/e9cca288c15f94a0ecf307240ad4d63e13b8c5cf))
- **hooks:** enable agy SessionStart hook and render startup systemMessage ([9f0947b](https://github.com/nicsuzor/academicOps/commit/9f0947b60aef88d0b8248c902516080a4963c439))
- **hooks:** enable agy SessionStart hook and render startup systemMessage ([3e12ecf](https://github.com/nicsuzor/academicOps/commit/3e12ecf746ab9b910503624ed7f1e5ae9e508fcd))
- **hooks:** narrow relation target types before adding to connected statements ([7be80df](https://github.com/nicsuzor/academicOps/commit/7be80dfad3b812c6e7c03af6fa3a35d752c26fb1))
- **hooks:** record premise verdicts on task-record handbacks and enforce consistency ([ca46c48](https://github.com/nicsuzor/academicOps/commit/ca46c482c1ff5229dab4472a1a011751b4cab846))
- **hooks:** record premise verdicts on task-record handbacks and enforce consistency ([56765ff](https://github.com/nicsuzor/academicOps/commit/56765ff958f32022784ec3439194eb1b46ec319e))
- **hooks:** separate SubagentStart honesty from PostToolBatch and UserPromptSubmit hearsay ([fc676ea](https://github.com/nicsuzor/academicOps/commit/fc676ea3d386d64e5cc9fd6a638e9ae259c67933))
- **hooks:** separate SubagentStart honesty from PostToolBatch and UserPromptSubmit hearsay ([87cd59e](https://github.com/nicsuzor/academicOps/commit/87cd59ed9530855d8adab932c6a54b412dbd2049))
- **hooks:** use uv run python in hearsay_gate and phoenix_transcript ([374e586](https://github.com/nicsuzor/academicOps/commit/374e586c2d2a5a04ad886cfb095c2d019c22c3bb))
- **hydration:** pass snippet detail and limit 5 to eliminate prompt truncation ([115783a](https://github.com/nicsuzor/academicOps/commit/115783a4a1e27beeb88785cdebe041d09958c7da))
- **hydration:** pass snippet detail and limit 5 to eliminate prompt truncation ([448aaa1](https://github.com/nicsuzor/academicOps/commit/448aaa11fd1db8348d05f12f774cceabca5756dc))
- **ida-telegram:** address PR review requirements for feedback callbacks ([ed677fa](https://github.com/nicsuzor/academicOps/commit/ed677faa8abfc6167af65179f3db061aa24d0da3))
- **ida-telegram:** address review requirements by removing heuristics and using explicit fields ([12be827](https://github.com/nicsuzor/academicOps/commit/12be827efc064a354daec681a39cba51e88f5310))
- **ida-telegram:** eliminate candidate path probing and fallback env per review ([4ed8173](https://github.com/nicsuzor/academicOps/commit/4ed81733241611dad0790995967c8f9f80a966a0))
- **ida-telegram:** fix voice in and out ([5d3d056](https://github.com/nicsuzor/academicOps/commit/5d3d056cac0c04792d0282b1ba414f86e5e5d87f))
- **ida-telegram:** fix voice-in cwd/env inheritance and implement Gemini 3.8 Flash TTS voice-out ([2ad3bbc](https://github.com/nicsuzor/academicOps/commit/2ad3bbc52f5372bfa8d598673f954534c91f7c39))
- **ida-telegram:** require explicit reason when closing questions ([563c4fc](https://github.com/nicsuzor/academicOps/commit/563c4fc8e67bb70f4bd1359d17b79d5ad623aa24))
- **ida-telegram:** resolve six verification defects ([#2932](https://github.com/nicsuzor/academicOps/issues/2932)) ([bb6ebf8](https://github.com/nicsuzor/academicOps/commit/bb6ebf8a963937ec4c5c8be8ad593161d33350a6))
- **ida-telegram:** serve details capability endpoints without session auth ([4e112cf](https://github.com/nicsuzor/academicOps/commit/4e112cf67d5fb151341a6522f8d00a990099e6db))
- **ida-telegram:** serve details capability endpoints without session auth ([6fedc1b](https://github.com/nicsuzor/academicOps/commit/6fedc1b71fe88e5d7cb7c49a17fe51f0f9882990))
- **ida-telegram:** support mini_app_only in socket server and harden details handling ([ffc15dc](https://github.com/nicsuzor/academicOps/commit/ffc15dc67baa18f508413caa1477fbbb339d6f41))
- **ida-telegram:** write the reply text before running speak.sh ([97bd1c2](https://github.com/nicsuzor/academicOps/commit/97bd1c2434601d85360fbe8a154f595a0af5ea4e))
- **ida-telegram:** write the reply text before running speak.sh ([57efc30](https://github.com/nicsuzor/academicOps/commit/57efc30bfc7fbe746473c5054607f601bc6d55b7))
- **ida:telegram:** read thumbs-down as about failure without asking to classify ([764d953](https://github.com/nicsuzor/academicOps/commit/764d95334fa1e6d42bac80f163b9eff9314f7a34))
- **ida:telegram:** read thumbs-down as about failure without asking to classify ([bf179e6](https://github.com/nicsuzor/academicOps/commit/bf179e6ed8bbc0eacbdc1310861638cb5c7457ce))
- **ida:** absent block leaves gate armed awaiting verdict rather than clearing ([c58b81f](https://github.com/nicsuzor/academicOps/commit/c58b81f0c0d300064b507cee234e1463a71927be))
- **ida:** absent expected block keeps gate shut and refuses PASS until returned for revision ([7642cae](https://github.com/nicsuzor/academicOps/commit/7642cae16a0b9916c1374d8dac497931582912e8))
- **ida:** address review findings on Argdown argument gating ([86338e8](https://github.com/nicsuzor/academicOps/commit/86338e81d43d2192a54998adcc9a700c63651922))
- **ida:** arm premise-check gate on all incoming agent messages independent of identity ([6b60364](https://github.com/nicsuzor/academicOps/commit/6b60364c34505e55b168896fa2ceb1763a5b1566))
- **ida:** arm premise-check gate on all incoming agent messages independent of identity ([3c500b5](https://github.com/nicsuzor/academicOps/commit/3c500b50d8fed2e345cde8cc12381427398f644f))
- **ida:** arm premise-check gate on teammate-message reports ([0209b63](https://github.com/nicsuzor/academicOps/commit/0209b63671bd10f02bcaf65fdd6731e3390f475f))
- **ida:** arm premise-check gate on teammate-message reports ([5875949](https://github.com/nicsuzor/academicOps/commit/58759494b9e8d336bd757dbc08b268a6a5461b83))
- **ida:** arm the gate on agy only when another agent's message arrives ([50a6342](https://github.com/nicsuzor/academicOps/commit/50a63425c49e5d308935899f1f22ca99d5e3d6cd))
- **ida:** arm the premise-check gate only when a report or direction arrives ([1aa117c](https://github.com/nicsuzor/academicOps/commit/1aa117c565fc2a7a7ea992c70888e6b585692e85))
- **ida:** arm the premise-check gate only when a report or direction arrives ([fcb5b21](https://github.com/nicsuzor/academicOps/commit/fcb5b21cc106310cdc8832e41319addbd458322a))
- **ida:** close [#2811](https://github.com/nicsuzor/academicOps/issues/2811) QA defects in ida/sara split and verdict gate ([#2981](https://github.com/nicsuzor/academicOps/issues/2981)) ([b46e004](https://github.com/nicsuzor/academicOps/commit/b46e0049360c1e66981f1cba49c77e52324fecbc))
- **ida:** deduplicate taxonomy and comply with process-not-actor ([7b3ee1e](https://github.com/nicsuzor/academicOps/commit/7b3ee1eccd6af0ab9c41f64bdf717d13665443d7))
- **ida:** default PKB hook tool prefix to pkb_ ([7e22eb9](https://github.com/nicsuzor/academicOps/commit/7e22eb90b436dd0d1479962b170494cbf5d91996))
- **ida:** default PKB hook tool prefix to pkb_ ([e5aee0f](https://github.com/nicsuzor/academicOps/commit/e5aee0fbc288545b8b474c6352911608539d5f18))
- **ida:** deliver honesty reminder to subagents and unify hearsay arming across prompt and tool events ([dcbdfd4](https://github.com/nicsuzor/academicOps/commit/dcbdfd45ab685441726c11f26d090b2bb605832b))
- **ida:** enforce hydration and validation in ida hooks ([90b517d](https://github.com/nicsuzor/academicOps/commit/90b517d08a7be84e13ce7c8a9a4a194c17a5e78e))
- **ida:** fire the hearsay reminder only on a completed subagent result, and guard the gate against spawns ([e1ddd3f](https://github.com/nicsuzor/academicOps/commit/e1ddd3f0954bdaee062a20eea5142fcc1e6d9424))
- **ida:** include peer reports and channel messages in hydration, remove PKB_HYDRATE ([908ecea](https://github.com/nicsuzor/academicOps/commit/908ecea228b914ac804cdbf9319b4e6db6885da1))
- **ida:** key foreground dispatch on a completed result, not tool_input ([c1a1a2b](https://github.com/nicsuzor/academicOps/commit/c1a1a2bc66999233538d939f260e9d3f80eb6f8b))
- **ida:** one report channel from launched subagents ([f0172ef](https://github.com/nicsuzor/academicOps/commit/f0172ef1b48e9a32b7398fca020db98433ef38f0))
- **ida:** one report channel from launched subagents ([13d26c7](https://github.com/nicsuzor/academicOps/commit/13d26c7cd8c74a2c6cde2d96dea00632fa5d8046))
- **ida:** refine separate dispatch rule across ida, sara, and pauli to align with role boundaries ([463bce5](https://github.com/nicsuzor/academicOps/commit/463bce5de07235970442be0a1a56b8bda114d36a))
- **ida:** refuse invalid PASS parser checks without disarming gate, and add scaffold support ([76a31ab](https://github.com/nicsuzor/academicOps/commit/76a31ab556e605aa64d547417bf8e7d5e5d941aa))
- **ida:** remediate PR [#3156](https://github.com/nicsuzor/academicOps/issues/3156) review comments and unify argdown format (aops_ac6c4b14) ([f8848b6](https://github.com/nicsuzor/academicOps/commit/f8848b684f7a2dbc230ecb97981c075f5b80c8ab))
- **ida:** report inbound failures and degraded outputs instead of workarounds ([#3021](https://github.com/nicsuzor/academicOps/issues/3021), [#3022](https://github.com/nicsuzor/academicOps/issues/3022)) ([1775f05](https://github.com/nicsuzor/academicOps/commit/1775f05813455ce292f946fcfbd68aa2760afd4c))
- **ida:** report inbound failures and degraded outputs instead of workarounds ([#3021](https://github.com/nicsuzor/academicOps/issues/3021), [#3022](https://github.com/nicsuzor/academicOps/issues/3022)) ([ff3c0fe](https://github.com/nicsuzor/academicOps/commit/ff3c0fea41e9b89c516c22a034a2e8ce088b4bec))
- **ida:** resolve argdown binary across env, node_modules, and PATH, and sanitise markdown punctuation ([dc2d648](https://github.com/nicsuzor/academicOps/commit/dc2d64808ab9cbbcd102a271224f1da3268052e7))
- **ida:** strengthen evidence contract boundaries and fix hearsay and verdict parser defects at source (aops_4db4eb3d) ([0e0eaee](https://github.com/nicsuzor/academicOps/commit/0e0eaeecf53a69ff3caee1f552018a08b741f566))
- **ida:** support glued result closing fences and unwrap task notifications ([99473bb](https://github.com/nicsuzor/academicOps/commit/99473bbda30344a681dffaee36ff732cf973fe7a))
- **ida:** support glued result closing fences and unwrap task notifications ([77f4a47](https://github.com/nicsuzor/academicOps/commit/77f4a475cea64dd6a8b6fcb5208e0d78490c4f99))
- **ida:** support multiple inference line validation and parsing in premise check ([400c73e](https://github.com/nicsuzor/academicOps/commit/400c73e3ebffff87dae7ba733dac1d3543d1576d))
- **install:** resolve review findings for exception handling, fallback defaults, and synced plugin management ([8cda0d6](https://github.com/nicsuzor/academicOps/commit/8cda0d6c3c9a3f19f60de5aaaf5332672cbae92a))
- **instructions:** keep mechanism in summary briefs and test premise check against ask needs ([55bb6c4](https://github.com/nicsuzor/academicOps/commit/55bb6c4dacb27a3413f9de372c4fa97c8c9a01fa))
- **instructions:** keep mechanism in summary briefs and test premise check against ask needs ([68104ca](https://github.com/nicsuzor/academicOps/commit/68104caca25106feaf6a9c7e87d2a17ef176efb3))
- **observability:** route /session-trace through MCP proxy & emit full aops-debug OTel traces ([f0d8669](https://github.com/nicsuzor/academicOps/commit/f0d86691b6f67418b2e08db9faa76388a76547e2))
- **observability:** route session-trace through MCP proxy and emit full aops-debug OTel traces ([42f451b](https://github.com/nicsuzor/academicOps/commit/42f451bdbd9a78e09855009d5e4efda3ea073b72))
- **release:** restore clean plugins tree on main and isolate built distributions ([638d8aa](https://github.com/nicsuzor/academicOps/commit/638d8aa9ca24486507c8a9414199fab3819b636d))
- **research-pipeline:** fail fast in parquet export and scrub private repo references ([21ab6fd](https://github.com/nicsuzor/academicOps/commit/21ab6fdac02e46b3d5c185c174dd2b5ec0f80f8b))
- **research-pipeline:** fail fast in parquet export and scrub private repo references ([6ef12a3](https://github.com/nicsuzor/academicOps/commit/6ef12a3911ccc0bcc11066f1c9bed1a3521e2569))
- **review:** address rule-compliance and alignment review findings ([757370e](https://github.com/nicsuzor/academicOps/commit/757370e0dc0c7c58a0e662549304a91909dd1e65))
- **review:** address rule-compliance review findings on modular review roles ([2e4a84b](https://github.com/nicsuzor/academicOps/commit/2e4a84b399824d469fcd4deadd5979bf3bc1f74d))
- **routing:** address strategic review findings for tg 170 routing ruling ([4e9a3bb](https://github.com/nicsuzor/academicOps/commit/4e9a3bbe3fa37738e5efb782f967185756e0a451))
- **specs:** deduplicate Pauli proportionality check in ENFORCEMENT-MAP ([0f228a0](https://github.com/nicsuzor/academicOps/commit/0f228a02c56afda70047d07c0f040bd2d4665562))
- **test:** ensure data directory exists for duckdb pipeline test ([bd632b6](https://github.com/nicsuzor/academicOps/commit/bd632b600153239ed2259f0791042021c2cbb5f5))
- **up:** replace mechanism-first preference with instruction-first default in step 3 ([01b12d7](https://github.com/nicsuzor/academicOps/commit/01b12d7073f9aa5bd5cf288896acfe2d1ae179be))
- **up:** replace mechanism-first preference with instruction-first default in step 3 ([62094a5](https://github.com/nicsuzor/academicOps/commit/62094a558e714a004e39b06415af418bca7da423))

### Code Refactoring

- **decompose:** generalise skill to remove framework-specific references ([a0658af](https://github.com/nicsuzor/academicOps/commit/a0658af4f6983ee8abc2062fa19e522454c5d519))
- **ida-telegram:** move telegram skill to ida-telegram package and generalize ([f78e94b](https://github.com/nicsuzor/academicOps/commit/f78e94bfa030d0fb4d8a9136b4b20b5a6dd22f76))
- **ida:** retire quiet channel reply path and dead hook functions ([62c979a](https://github.com/nicsuzor/academicOps/commit/62c979ae550080c51247d1bbedf18b9e6ec39352))
- **ida:** state brevity and question caps once in governing files ([65dfa1e](https://github.com/nicsuzor/academicOps/commit/65dfa1e5eda89fabaabd32556c1a0eab4c509870))
- **ida:** state each brevity cap once in the file that governs its surface ([35f7a9b](https://github.com/nicsuzor/academicOps/commit/35f7a9bccb9ec59eadb34ae2ffdf8ace4f46bdc1))
- **ida:** unify hearsay triggers, deduplicate activation logic, and rename premise-check gate ([bebf96f](https://github.com/nicsuzor/academicOps/commit/bebf96f85b8fdbb46cc916a9f5d2a407ecbb2acc))
- **ida:** unify hearsay triggers, deduplicate activation logic, and rename premise-check gate ([cb745e2](https://github.com/nicsuzor/academicOps/commit/cb745e2715849796ef1716464399a2c0a5ee5cd4))
- **instructions:** generalize over-specific rules and enforce craft quality gates ([14f55f9](https://github.com/nicsuzor/academicOps/commit/14f55f956142bd344ce709c86607f636367159c4))
- **instructions:** generalize over-specific rules and enforce craft quality gates ([c975ad8](https://github.com/nicsuzor/academicOps/commit/c975ad80a2a559e62cfd7c0465a527dd82c4af62))
- **pkb:** incorporate remaining skill and workflow cleanups from [#3177](https://github.com/nicsuzor/academicOps/issues/3177) ([2a7c4ff](https://github.com/nicsuzor/academicOps/commit/2a7c4ff20aaf387072c225dfc8c040a53e1a5556))

### Documentation

- **enforcement:** document premise-check gate every-agent scope in ENFORCEMENT-MAP.md ([c99edad](https://github.com/nicsuzor/academicOps/commit/c99edad995d771087a8e2160be06588ff067b2ee))
- **enforcement:** fill evidence-contract gaps in ENFORCEMENT-MAP.md ([1025c80](https://github.com/nicsuzor/academicOps/commit/1025c80481605f2b5b04803a80f50c76f30eaa3e))
- **enforcement:** fill evidence-contract gaps in ENFORCEMENT-MAP.md ([3e484c9](https://github.com/nicsuzor/academicOps/commit/3e484c9aa456ce4ec85210712ecbf85f3a1718fd))
- **enforcement:** link live register ENFORCEMENT-MAP.md in enforcement.md ([baecffe](https://github.com/nicsuzor/academicOps/commit/baecffe3101cc7af3772f5b0436c72b957e03a86))
- **enforcement:** link live register ENFORCEMENT-MAP.md in enforcement.md ([87056d2](https://github.com/nicsuzor/academicOps/commit/87056d2fa173c2cdf9f873f3a2fa35de7d08c317))
- **enforcement:** populate enforcement map and replace layer/pyramid framing with short names ([41d7513](https://github.com/nicsuzor/academicOps/commit/41d75136a6d925267fc66647f8e47751f7ff103b))
- **enforcement:** remove separate sign-off step in favor of premise-check and reasoned handbacks ([63910e1](https://github.com/nicsuzor/academicOps/commit/63910e14ea5e671ebc2903d2c09a6649c9cf997f))
- **enforcement:** remove separate sign-off step in favor of premise-check and reasoned handbacks ([bab206f](https://github.com/nicsuzor/academicOps/commit/bab206f3869712de197dc4bb86da5b5868ffebf6))
- **enforcement:** state task-contract boundary principle for worker handbacks ([6f1ffe7](https://github.com/nicsuzor/academicOps/commit/6f1ffe70243901ac2d19ebc4df03a4e65301bd7f))
- **enforcement:** state task-contract boundary principle for worker handbacks ([3ef2dd6](https://github.com/nicsuzor/academicOps/commit/3ef2dd6e1c9a79ed538c85447e0d26a29eef2a04))
- **enforcement:** update premise-check gate scope to all agents in ENFORCEMENT-MAP.md ([a2356bf](https://github.com/nicsuzor/academicOps/commit/a2356bf8f3424f5be91fbe6e8f35246f33397a90))
- **ida:** align caller delegation boundaries and receiver interference refusal ([d4179e2](https://github.com/nicsuzor/academicOps/commit/d4179e2325466f96804e656ccaf5d9b693ea5945))
- **ida:** inline premise-check report skeleton, basis phrases, and reason grammar ([5809865](https://github.com/nicsuzor/academicOps/commit/58098651cc269f64911356ddc5249a2795df28e9))
- **specs:** align enforcement map and graph valuation with brevity rules ([42afd61](https://github.com/nicsuzor/academicOps/commit/42afd61036628c9493838278afc0127ddb2a11ce))
- **specs:** align evidence contract spec and enforcement map with scaled back gate ([16e7539](https://github.com/nicsuzor/academicOps/commit/16e7539ea865e533d58276e5a550f06d4f5ef004))
- **specs:** populate axiom enforcement map and reconcile enforcement specs ([0defd0b](https://github.com/nicsuzor/academicOps/commit/0defd0bb5842cadbea383d151f5ae52ac4a6185a))
- **specs:** specify per-persona Telegram bot command menus ([750a551](https://github.com/nicsuzor/academicOps/commit/750a55191d6fe77d993688c9a16ff05cc8e6d9f1))
- **specs:** specify telegram mini app dashboard integration and standalone hosting retirement ([7afc77e](https://github.com/nicsuzor/academicOps/commit/7afc77e59bc9ef4156bd37ca9c1aed12fa51a247))
- **specs:** specify telegram mini app dashboard integration and standalone hosting retirement ([27df47f](https://github.com/nicsuzor/academicOps/commit/27df47fc3232d2b50ffe691b65a3ae3f4f5487c4))
- **specs:** update evidence contract enforcement spec and fix hook imports and argdown whitespace ([420ef54](https://github.com/nicsuzor/academicOps/commit/420ef543a3df29ef00f808ce9c12ea114c1cc805))
- state what academicOps is in the README and package description ([c9344f9](https://github.com/nicsuzor/academicOps/commit/c9344f940beb9aedb39134e1c60eb54bd2a56c4c))
- state what academicOps is in the README and package description ([27023ea](https://github.com/nicsuzor/academicOps/commit/27023eabf24dc13ed040ecd29a027b77980d9948))
- stop sending PKB ids and trailers into public repo commits ([0638aa9](https://github.com/nicsuzor/academicOps/commit/0638aa90d14a3b606e7d57cccfdb0120f48b92a9))
- **taxonomy:** drop cross-reference and redirect stub remedies for subsumed docs ([fa7851b](https://github.com/nicsuzor/academicOps/commit/fa7851b1ee62de443fb26450b77ecab10f003592))
- **taxonomy:** drop cross-reference and redirect stub remedies for subsumed docs ([399b1d5](https://github.com/nicsuzor/academicOps/commit/399b1d5651d414ca14a76b0ef41627e804298ef5))

### CI/CD

- **release:** adapt release-please trigger to release/v1.0-rc0 and target ref_name ([b0c7768](https://github.com/nicsuzor/academicOps/commit/b0c7768b1a7755c59ffc3741642808efbaa44da4))

### Tests

- **fixtures:** add public repo PR fixture with data boundaries violations ([7037681](https://github.com/nicsuzor/academicOps/commit/7037681048d009c520a723aa39479074d12df16f))
- **ida-telegram:** add failing tests for question listing with origin fields and close route ([baa3099](https://github.com/nicsuzor/academicOps/commit/baa30991571d11de41f80a101835a41ae98bd4cb))
- **ida:** a spawn acknowledgement fires no hearsay reminder ([e3e7e84](https://github.com/nicsuzor/academicOps/commit/e3e7e84b9b8497b6dd9d2cba4634c6e42a0d9c0b))
- **ida:** add reproducing test for glued result closing fence in premise-check gate ([8b5337d](https://github.com/nicsuzor/academicOps/commit/8b5337d8ba7c799fce0e043802cc48fc6b9bd6ed))
- **ida:** agy SYSTEM_MESSAGE turns arm the gate only on a report or direction ([10d7726](https://github.com/nicsuzor/academicOps/commit/10d772680434714906b8cffef82b97cdf7937f4b))
- **ida:** guard the premise-check gate against arming on spawns and wakes ([0083e4e](https://github.com/nicsuzor/academicOps/commit/0083e4e0a5ef42ea5d6891119da372dee6b4d091))
- **ida:** premise-check gate arms only when a report or direction arrives ([b2023d8](https://github.com/nicsuzor/academicOps/commit/b2023d8ed5fb27e3ea5a395692b3275692a725cf))
- **rbg:** verify wf-rbg only names shipped axioms ([a303c4a](https://github.com/nicsuzor/academicOps/commit/a303c4afe6edcf20f4e61931fe342f6576c7e763))

### Miscellaneous

- **axioms:** drop reference clause from single-source-of-truth axiom ([931d4e6](https://github.com/nicsuzor/academicOps/commit/931d4e6c7f7cf6c4a2f7f19d3ab6e5ec4b0976b9))
- **axioms:** drop reference clause from single-source-of-truth axiom ([5fcbd0a](https://github.com/nicsuzor/academicOps/commit/5fcbd0a3ed6be79aabb6a5aa9517ed95d8f4110f))
- **templates:** replace Gemini pro model reference with flagship model wording ([ba4e515](https://github.com/nicsuzor/academicOps/commit/ba4e515be2c61ef6166ec3e4dbd08badc6f4ebc8))
- **templates:** replace Gemini pro model reference with flagship model wording ([603f8b0](https://github.com/nicsuzor/academicOps/commit/603f8b0d7b04788457949e0f1806a8b5d5158378))
- publish v0.10.25+g638d8aa9 distribution to main [skip ci] ([4e58059](https://github.com/nicsuzor/academicOps/commit/4e58059e1fdd526b7af4d8379c99ebafc6d036ab))
- publish v0.10.25+gd82333aa distribution to main [skip ci] ([b889379](https://github.com/nicsuzor/academicOps/commit/b889379a07528634a9d0dbf341f7e7b1fd33ec9f))
- **release/v1.0-rc0:** release 0.10.26 ([eafb50e](https://github.com/nicsuzor/academicOps/commit/eafb50e2a590a528909e342fb24099b0cc9e3b0d))
- **release/v1.0-rc0:** release 0.10.26 ([be3a1a8](https://github.com/nicsuzor/academicOps/commit/be3a1a8867d35f6acee656039aca04585ba84b0e))
- **release:** merge release/v1.0-rc0 into main ([d82333a](https://github.com/nicsuzor/academicOps/commit/d82333aa0e429cadfe9ff150b346319b8cf3add6))
- update uv.lock for release ([121e060](https://github.com/nicsuzor/academicOps/commit/121e060e3d20b2ab369fd2facfafba4265fcf2a0))

## [0.10.25](https://github.com/nicsuzor/academicOps/compare/v0.10.24...v0.10.25) (2026-10-20)

### Features

- **ida-telegram:** drop 👍/👎 reply buttons; option buttons on questions ([18f5561](https://github.com/nicsuzor/academicOps/commit/18f5561b72b064c52eb1cc08898f3e1de57aa36b))
- **ida-telegram:** drop 👍/👎 reply buttons; option buttons on questions ([198e510](https://github.com/nicsuzor/academicOps/commit/198e5101b0b621753cf9d35908f435a7010320cb))
- **ida:telegram:** act on a 👎 reaction ([3b5a1a4](https://github.com/nicsuzor/academicOps/commit/3b5a1a4b9777fc21390470e8ecde3607297ff78d))
- **ida:telegram:** act on a 👎 reaction instead of a 👎 button ([e5b268e](https://github.com/nicsuzor/academicOps/commit/e5b268e79e22141d7a2a8ce5d691bddb6e3c7755))
- **ida:telegram:** keep thumbs down as an instruction ([1e2f700](https://github.com/nicsuzor/academicOps/commit/1e2f700aa6399fe11664363a22094d968079aec2))
- **ida:** file compliance consequences as background tasks in decision conversations ([#2987](https://github.com/nicsuzor/academicOps/issues/2987)) ([492af1f](https://github.com/nicsuzor/academicOps/commit/492af1faf176b878ae7b102dd37732dee66b5ad6))
- **ida:** hydrate prompts via direct stdlib HTTP POST to PKB ([#3018](https://github.com/nicsuzor/academicOps/issues/3018)) ([c0a825f](https://github.com/nicsuzor/academicOps/commit/c0a825f71529cd42cefd5c25d280c71fc2d8a8f3))
- **observability:** add caller session to MCP calls for Claude Code and agy ([#2976](https://github.com/nicsuzor/academicOps/issues/2976)) ([b534436](https://github.com/nicsuzor/academicOps/commit/b5344369152d79a2db52f91afbc1a70ace5da606))
- **telegram:** implement mini app channel bridge and update dashboard spec ([#3004](https://github.com/nicsuzor/academicOps/issues/3004)) ([d09b875](https://github.com/nicsuzor/academicOps/commit/d09b8751a0d65c5cedaa72d87b6bfbd506be55cb))
- **workflow-library:** show every template across all tiers in list mode ([#2986](https://github.com/nicsuzor/academicOps/issues/2986)) ([55e75f9](https://github.com/nicsuzor/academicOps/commit/55e75f9afe8073a7b5cd6916fd38070b78ce123d))

### Bug Fixes

- **dump:** deliver commits only where task Output names and remove fragment ([#2980](https://github.com/nicsuzor/academicOps/issues/2980)) ([6ba545c](https://github.com/nicsuzor/academicOps/commit/6ba545ca3ce687fba474cfbdecf8b3bb5605a3f2))
- **hooks:** SessionStart raises when PKB_MCP_URL is unset ([#3026](https://github.com/nicsuzor/academicOps/issues/3026)) ([c67611c](https://github.com/nicsuzor/academicOps/commit/c67611cee3c61c7f85872554ec6fefaf292836f7))
- **ida:** hydrate agy prompts from the turn transcript ([#3014](https://github.com/nicsuzor/academicOps/issues/3014)) ([e67ceea](https://github.com/nicsuzor/academicOps/commit/e67ceeaa85e4db6df80487ab891078b102ce8379))
- **ida:** make SessionStart startup line fields meaningful ([4b452c0](https://github.com/nicsuzor/academicOps/commit/4b452c02ce2f1261cbe26357a482ded546a3e0c9))
- **ida:** make SessionStart startup line fields meaningful ([057da51](https://github.com/nicsuzor/academicOps/commit/057da51e19bf2afd685a2c4dacd05610a435458c))
- **ida:** remove fallbacks and comply with review requirements on PR [#3015](https://github.com/nicsuzor/academicOps/issues/3015) ([45fe612](https://github.com/nicsuzor/academicOps/commit/45fe612b6c3f25d58baf9253c1b4d93697b871be))
- **rbg:** axioms bind artifacts -- evaluate mechanisms by effect and consequence ([#3017](https://github.com/nicsuzor/academicOps/issues/3017)) ([d3bf20b](https://github.com/nicsuzor/academicOps/commit/d3bf20bb83732a240c847ea8b009b8203ccd53da))
- **reconcile:** enforce single-flight, protect claimed tasks, and clarify escalation ([#2969](https://github.com/nicsuzor/academicOps/issues/2969)) ([73eb586](https://github.com/nicsuzor/academicOps/commit/73eb586e22f561eeba0ee7abb4b62a3aa4a30b17))
- **skills:** update PKB code-mode interface and clarify handover Argdown requirements ([#3007](https://github.com/nicsuzor/academicOps/issues/3007)) ([affdea5](https://github.com/nicsuzor/academicOps/commit/affdea55cba8281d507054391573b764fda8635f))
- **tests:** a test must catch a nameable defect; stop workflows requiring tests for unchanged code ([0a5bcef](https://github.com/nicsuzor/academicOps/commit/0a5bcefafa773c2bce818feb520f033cbe4d2fa2))
- **tests:** a test must catch a nameable defect; stop workflows requiring tests for unchanged code ([b927eca](https://github.com/nicsuzor/academicOps/commit/b927eca5d2b78c9ff2d6d4c37381a9060278573d))
- **tests:** replace private endpoint URLs in tests with example.com ([#3025](https://github.com/nicsuzor/academicOps/issues/3025)) ([09fdca7](https://github.com/nicsuzor/academicOps/commit/09fdca7ecd39d3d193e5729691e1b9e2daad5137))
- **tracer:** omit user.id instead of exporting "unknown" ([#3008](https://github.com/nicsuzor/academicOps/issues/3008)) ([06078c6](https://github.com/nicsuzor/academicOps/commit/06078c6a5d85db65d2ee75241713697894ea2b99))

### Tests

- **build:** delete change-detector test of the dist template inventory ([81253f1](https://github.com/nicsuzor/academicOps/commit/81253f113bfefeea4d233bf7d7f9d6af5a6e78e9))
- delete echo, mirror and tautological tests ([#3027](https://github.com/nicsuzor/academicOps/issues/3027)) ([edbf044](https://github.com/nicsuzor/academicOps/commit/edbf04411e4c81065861e1a274dbfe2c1db985f4))

## [0.10.24](https://github.com/nicsuzor/academicOps/compare/v0.10.23...v0.10.24) (2026-10-18)

### Bug Fixes

- **ida:** read DISPATCHER_/WORKER_MCP_TOKEN_* in the PKB prompt hook ([#3009](https://github.com/nicsuzor/academicOps/issues/3009)) ([2aa8540](https://github.com/nicsuzor/academicOps/commit/2aa8540d8e1a3afaa4a651e74a9f4330f8591bd7))

## [0.10.23](https://github.com/nicsuzor/academicOps/compare/v0.10.22...v0.10.23) (2026-10-18)

### Features

- **reify:** reconcile task body length with inlined template steps ([#2998](https://github.com/nicsuzor/academicOps/issues/2998)) ([16780ea](https://github.com/nicsuzor/academicOps/commit/16780eab324fe4b308f10fc2dfb0e243d2a3398d))
- **skills:** pass sub-project signal on note creation from PKB artefacts ([#2982](https://github.com/nicsuzor/academicOps/issues/2982)) ([173ae48](https://github.com/nicsuzor/academicOps/commit/173ae481828ce1ff77507af5b50c5d3ef36797c9))

### Bug Fixes

- **ida-telegram:** group consecutive blockquotes into single multi-line entity ([#2977](https://github.com/nicsuzor/academicOps/issues/2977)) ([343a7c9](https://github.com/nicsuzor/academicOps/commit/343a7c98a92397fd3e92a1d5a1ead569aed98b93))
- **rbg:** make rbg self-contained in the rbg plugin, axioms as rbg:axioms ([#3000](https://github.com/nicsuzor/academicOps/issues/3000)) ([976f799](https://github.com/nicsuzor/academicOps/commit/976f799958acef6c26dd9182c79a9a2cabb68b64))
- **tracer:** shared agent name resolver without defaults ([#2994](https://github.com/nicsuzor/academicOps/issues/2994)) ([e6bed85](https://github.com/nicsuzor/academicOps/commit/e6bed85f4c27ff2b825279ea079c1007030e475c))

### Documentation

- **ida:** rewrite prompt-hydration spec around authenticated HTTP search ([#2997](https://github.com/nicsuzor/academicOps/issues/2997)) ([d937b82](https://github.com/nicsuzor/academicOps/commit/d937b8263cfe6efd39745fff68fecbcc9d94f6a5))
- **premise-check:** forbid receipt-only peer messages ([#2979](https://github.com/nicsuzor/academicOps/issues/2979)) ([788bb55](https://github.com/nicsuzor/academicOps/commit/788bb55c061589503d43e749135ff4b2ffa16197))
- **specs:** add telegram mini app dashboard integration spec ([#2996](https://github.com/nicsuzor/academicOps/issues/2996)) ([9878b9f](https://github.com/nicsuzor/academicOps/commit/9878b9f93703a8124056f205d536d66d20256aa6))

## [0.10.22](https://github.com/nicsuzor/academicOps/compare/v0.10.21...v0.10.22) (2026-10-18)

### Features

- **pauli:** state agent-price rule in pauli agent definition ([#2898](https://github.com/nicsuzor/academicOps/issues/2898)) ([e1ac324](https://github.com/nicsuzor/academicOps/commit/e1ac32454ca75543bb83a58380f8cddfac66ff6d))

### Bug Fixes

- **ci:** remove duplicate function definitions in claude_code_tracer and format CHANGELOG.md ([3ccdef5](https://github.com/nicsuzor/academicOps/commit/3ccdef5f96047fa138b4667a055b40a212b4597e))
- **ida-telegram:** 404 on stat errors, disable Bun dev error pages, follow symlinks ([1e3acd7](https://github.com/nicsuzor/academicOps/commit/1e3acd73a214d8b081762bf1f21c9e2a5e22fb66))
- **ida-telegram:** confine Mini App static files to app dir ([190c5f3](https://github.com/nicsuzor/academicOps/commit/190c5f3940781931927c978784d064a8ea457fa0))
- **ida-telegram:** confine Mini App static files to app dir ([b33bc02](https://github.com/nicsuzor/academicOps/commit/b33bc020ae98567317e3103e8e464cdd07343726))

### Code Refactoring

- **mcp:** rename PKB_MCP_TOKEN and POLECAT_MCP_TOKEN to DISPATCHER_MCP_TOKEN and WORKER_MCP_TOKEN ([1170f61](https://github.com/nicsuzor/academicOps/commit/1170f61c9f6e9cfc290df67623c6ba8c4ce0f277))

### Documentation

- **workflows:** drop legacy focus_score from wf-reconcile must-not list ([#2978](https://github.com/nicsuzor/academicOps/issues/2978)) ([f062a9e](https://github.com/nicsuzor/academicOps/commit/f062a9e8ecde8c12856473c7483285b80dc5364f))

## [0.10.21](https://github.com/nicsuzor/academicOps/compare/v0.10.20...v0.10.21) (2026-10-17)

### Bug Fixes

- **ci:** address PR [#2803](https://github.com/nicsuzor/academicOps/issues/2803) strategic review follow-ups for CI OTel hooks ([1335e26](https://github.com/nicsuzor/academicOps/commit/1335e261988fdbf06f7efee711be5793a0b059ad))
- **tests:** provide stub tracer for out-of-process premise-check verd… ([470e04a](https://github.com/nicsuzor/academicOps/commit/470e04ac58cbb3e32c1224ac8911ca7c59ca2ed9))
- **tests:** provide stub tracer for out-of-process premise-check verdict CLI tests ([a241f29](https://github.com/nicsuzor/academicOps/commit/a241f294d9f4ab93321544fe10327ddc976c28ab))
- **tracer:** emit turn root output atomically from hook payload ([e415cd0](https://github.com/nicsuzor/academicOps/commit/e415cd0830513eece01c7c7744f2727762905f89))

## [0.10.20](https://github.com/nicsuzor/academicOps/compare/v0.10.19...v0.10.20) (2026-10-17)

### Features

- **ida:** add wf-quick-fix universal workflow template ([09b0e69](https://github.com/nicsuzor/academicOps/commit/09b0e692c7a849ca1e24c61bb9ba930f329b46ed))
- **ida:** add wf-quick-fix universal workflow template ([ad1cbd9](https://github.com/nicsuzor/academicOps/commit/ad1cbd9c571dd3a48b37b59615dd65dba1a087f7))
- **tracer:** set llm.provider to anthropic on Claude hook LLM spans ([bfa62b3](https://github.com/nicsuzor/academicOps/commit/bfa62b3554810ba932e374c27d637a592908cae3))
- **tracer:** set llm.provider to anthropic on Claude hook LLM spans ([51a1f4e](https://github.com/nicsuzor/academicOps/commit/51a1f4e1c58652e5ecffbabf2252730e1f950896))
- **tracer:** set real Gemini model id and llm.provider on agy LLM spans ([6b82296](https://github.com/nicsuzor/academicOps/commit/6b82296cfba438fdadd2bfe442f7c867405d9121))
- **tracer:** set real Gemini model id and llm.provider on agy LLM spans ([ad42b32](https://github.com/nicsuzor/academicOps/commit/ad42b322380934b3e00d286d7c195d01937768d0))

### Bug Fixes

- **ida:** fail and escalate task on quick-fix destination test failure ([bd3bf21](https://github.com/nicsuzor/academicOps/commit/bd3bf214832715136be4072c4cf5a4b9e6871419))
- **premise-check:** fail verdicts whose span fails ([02b106d](https://github.com/nicsuzor/academicOps/commit/02b106da5612b35917823d2008d22570f052272a))
- **premise-check:** fail verdicts whose span fails ([591d5c2](https://github.com/nicsuzor/academicOps/commit/591d5c2940bb1fb3ed4f8967835bf9320a5772db))
- **tests:** prevent CI runner env leakage and make checkout root test portable ([dcaa1ac](https://github.com/nicsuzor/academicOps/commit/dcaa1aca384bcbf5c382c9b6ad6512d2528ee265))
- **tracer:** stop agy turn roots double-counting tokens; add spend story to observability spec ([146dcb4](https://github.com/nicsuzor/academicOps/commit/146dcb44ce5633fcbdec551a0381370ae5ab721b))
- **tracer:** stop agy turn roots double-counting tokens; spec spend story ([ee74a3f](https://github.com/nicsuzor/academicOps/commit/ee74a3f1f9b15d6b5de2f2c0888c1ad7a04ed37e))
- **tracing:** resolve POLECAT_TARGET_TASK and POLECAT_TASK in discover_config ([0f54df1](https://github.com/nicsuzor/academicOps/commit/0f54df11a13980033f20910926882147606c341c))
- **tracing:** set task.id on polecat worker spans ([333583f](https://github.com/nicsuzor/academicOps/commit/333583fff3bca490f5ac80f50b2b41d5b1d92b98))

### Documentation

- **tracer:** correct task.id docstrings to match tracer validation ([a5734a7](https://github.com/nicsuzor/academicOps/commit/a5734a780b65e1003f8f1b18f7e0022883ba5b1c))
- **tracer:** correct task.id docstrings to match tracer validation ([0900701](https://github.com/nicsuzor/academicOps/commit/0900701faebee1bfc47af9f1c14f97f2bc57546c))

### Miscellaneous

- **format:** compact markdown tables everywhere ([82a02b6](https://github.com/nicsuzor/academicOps/commit/82a02b633f831ea3c026ec0bc297ea1b2864b0a6))
- **format:** compact ragged markdown tables via dprint markdown 0.26.0 ([d31b2a6](https://github.com/nicsuzor/academicOps/commit/d31b2a6e1baae6528b7d8df8931b8f64eae6a7d6))
- ignore the compact-table reformat in git blame ([d8e3e91](https://github.com/nicsuzor/academicOps/commit/d8e3e91743541b162f14547771877b6200235f72))

## [0.10.19](https://github.com/nicsuzor/academicOps/compare/v0.10.18...v0.10.19) (2026-10-15)

### Features

- **workflows:** judge low-risk internal bugfixes by unblocked run ([71959ab](https://github.com/nicsuzor/academicOps/commit/71959ab3183faa2d64539fb427b31b40100cc569))
- **workflows:** judge low-risk internal bugfixes by unblocked run ([be8a90e](https://github.com/nicsuzor/academicOps/commit/be8a90e10562fb0fd96a8c508d41c4381cf998cb))

### Bug Fixes

- **debug,reify:** direct root-cause asks to examine mechanism lifecycle ([b5693cf](https://github.com/nicsuzor/academicOps/commit/b5693cfb5e42cd4bda35f71197ba87fea506e986))
- **debug,reify:** direct root-cause asks to examine mechanism lifecycle ([a283ab7](https://github.com/nicsuzor/academicOps/commit/a283ab7f60e028271b56336940df457e60d347ec)), closes [#2940](https://github.com/nicsuzor/academicOps/issues/2940)
- **hooks:** run each hook event through a single handler ([261b821](https://github.com/nicsuzor/academicOps/commit/261b82152073376c506256324b090fe5c48be1f7))
- **hooks:** run each hook event through a single handler and emit single-line systemMessage ([e053a48](https://github.com/nicsuzor/academicOps/commit/e053a48842f934d8a8ef6788d25f55657341f8ed))

### Documentation

- **polecat:** design silent James failure detection across launch, exit, and reconcile (aops_114f1631) ([1945d21](https://github.com/nicsuzor/academicOps/commit/1945d214733bf209fb37a475b9950d266b307bf4))
- **polecat:** specify silent James failure detection across launch, exit, and reconcile (aops_114f1631) ([1eb1394](https://github.com/nicsuzor/academicOps/commit/1eb1394965dfa0d49a987c2bd299e08722d5d94e))
- **specs:** rewrite observability spec for cross-surface correlation ([3705471](https://github.com/nicsuzor/academicOps/commit/37054710215a00233524c1b4a8429feef2cc23a7))
- **specs:** rewrite observability spec for cross-surface correlation ([d13e158](https://github.com/nicsuzor/academicOps/commit/d13e15810a42883caa453de5312bff5fce1dbfb9))

## [0.10.18](https://github.com/nicsuzor/academicOps/compare/v0.10.17...v0.10.18) (2026-10-15)

### Features

- **q:** specify in-place conversion for task-like mobile captures ([7b4aec6](https://github.com/nicsuzor/academicOps/commit/7b4aec6d0438c20f1ddfc93dd602c187ebe1cef4))
- **reify:** list source workflows and skills in task appendix ([2c36e47](https://github.com/nicsuzor/academicOps/commit/2c36e4783666d508064775d1a21da582e55f627b))

### Bug Fixes

- **ida-telegram:** bot runtime feedback row preservation, cancel handler, and FR-6.1/FR-9 verification ([20ee146](https://github.com/nicsuzor/academicOps/commit/20ee1466d5de34182b950f4091573e81a7fcdb1f))
- **ida-telegram:** implement Mini App Details, Review, Questions, and Anchor tabs ([47c784f](https://github.com/nicsuzor/academicOps/commit/47c784f1584bfe9d1787305106a581e6af75555c))
- **ida-telegram:** implement Mini App Details, Review, Questions, and Anchor tabs ([d1bbce2](https://github.com/nicsuzor/academicOps/commit/d1bbce239fd368e9e3689f086d56eebfb1ac4f45))
- **ida-telegram:** implement sendVoice delivery and FR-7 voice reply outcomes ([824e3b4](https://github.com/nicsuzor/academicOps/commit/824e3b4a7a522c0a6d6adbd3354a308f9b08c164))
- **ida-telegram:** implement sendVoice delivery and FR-7 voice reply outcomes ([aec63ac](https://github.com/nicsuzor/academicOps/commit/aec63acc150935d0620af999b435af1b4c72b847))
- **ida-telegram:** preserve non-feedback buttons on feedback callbacks, add fb:up toast and fb:cancel handler, and test FR-6.1/FR-9 ([8fa6ed7](https://github.com/nicsuzor/academicOps/commit/8fa6ed7513b55948ae52c3f5a35e9818791faf9c))
- **ida-telegram:** render Details button when reply is sent with detail ([8aacd99](https://github.com/nicsuzor/academicOps/commit/8aacd997983301148cc29b3a7dc838eb4edeafcc))
- **ida-telegram:** render Details button when reply is sent with detail ([70b4e3e](https://github.com/nicsuzor/academicOps/commit/70b4e3ea4e3bd67627cfab5311cb0b7ea4370e50))
- make the chained Toulmin skills parse and follow the single-source rule ([c21d170](https://github.com/nicsuzor/academicOps/commit/c21d170a8d83470745bd6d29057603a4f427b115))
- **tracer:** align agy hook tracer tool outputs, turn boundaries, and plugin enablement ([6990624](https://github.com/nicsuzor/academicOps/commit/6990624a5ba5731a689aff4453489b529da50107))

### Documentation

- **ida-telegram:** document Mini App tab behaviours ([14d2cf8](https://github.com/nicsuzor/academicOps/commit/14d2cf8c9642c7869e9186d5421492097487363b))
- **specs:** add Stop last_assistant_message fallback and agy tracer parity to otel-tracing spec ([dafd4bc](https://github.com/nicsuzor/academicOps/commit/dafd4bc22940ce703d89128dce9b2aa86a9b67ad))
- **specs:** add Stop last_assistant_message fallback and agy tracer parity to otel-tracing spec ([6223ae7](https://github.com/nicsuzor/academicOps/commit/6223ae7ea0555443401d4b7e3379a244b3b6e316))

### Build System

- per-plugin clients; ship ida-telegram for claude and openclaw only ([06512fa](https://github.com/nicsuzor/academicOps/commit/06512fa0119e63cf5de1823b7f8334f35b6f04bc))
- per-plugin clients; ship ida-telegram for claude and openclaw only ([a3bbe81](https://github.com/nicsuzor/academicOps/commit/a3bbe811e8a42897d70417d7398d7b487c31edab))

### Tests

- **ida-telegram:** add failing Mini App tab tests for FR-4.3 to FR-4.7 ([973b6f6](https://github.com/nicsuzor/academicOps/commit/973b6f6b9376c7d36b5cfb977a529743d379a861))

## [0.10.17](https://github.com/nicsuzor/academicOps/compare/v0.10.16...v0.10.17) (2026-10-14)

### Features

- **ida:** implement evidence-contract enforcement and hook triggers (aops_d26b4416) ([a4917ca](https://github.com/nicsuzor/academicOps/commit/a4917cabc3cff1920b6445a55fce7cbb13abf5c3))
- **ida:** implement evidence-exchange contract and hook triggers (aops_d26b4416) ([e57bba5](https://github.com/nicsuzor/academicOps/commit/e57bba5522477b37c67891deda3c3672138f8016))
- **ida:** make /pull require /dump with Argdown proof in release body ([7b31921](https://github.com/nicsuzor/academicOps/commit/7b3192114265dfa964856d53a2dd459bcc2c9a3a))
- **ida:** make /pull require /dump with Argdown proof in release body ([a3eef54](https://github.com/nicsuzor/academicOps/commit/a3eef5475358b3ffa8e5e880650a3a3a9300384c))

### Bug Fixes

- **build:** populate dist/plugins/ for agy multi-plugin installation ([764d19b](https://github.com/nicsuzor/academicOps/commit/764d19bda4162301e404a879d82b881e3a7f943d))
- **build:** populate dist/plugins/ for agy multi-plugin installation ([58ac099](https://github.com/nicsuzor/academicOps/commit/58ac09982fc6d80c5aa9a3819eabe82141bfd2a6))
- **ida-telegram:** serialize channel notification meta values as strings ([50f2ab6](https://github.com/nicsuzor/academicOps/commit/50f2ab60565473c9f24e3ccc8df3a6ce2b68cd78))

### Documentation

- **specs:** add draft unified OTel tracing and emitter dedup spec (aops_0bdf8d62) ([b44641b](https://github.com/nicsuzor/academicOps/commit/b44641bdb24085bffe2067f1cae6ca9f6de88a11))
- **specs:** add unified OpenTelemetry tracing and emitter architecture spec ([8d5ab90](https://github.com/nicsuzor/academicOps/commit/8d5ab90a4892ddb45a9b341547f4dc9f5e21cf57))
- **specs:** address PR [#2911](https://github.com/nicsuzor/academicOps/issues/2911) review feedback and remove personal migration section ([ab8f3a3](https://github.com/nicsuzor/academicOps/commit/ab8f3a3ca26a08e0bdce78f0f4dd1d361370dde1))
- **specs:** apply strategic-review fixes to otel-tracing spec ([5070890](https://github.com/nicsuzor/academicOps/commit/507089029b7bc9a8453907e72a879676b585d556))

## [0.10.16](https://github.com/nicsuzor/academicOps/compare/v0.10.15...v0.10.16) (2026-10-13)

### Features

- **ida-telegram:** add native Telegram bot commands for Ida ([6a501b6](https://github.com/nicsuzor/academicOps/commit/6a501b6031db1b05f317db7d665d5ae326997b4f))
- **ida-telegram:** register native Telegram bot commands and bare-tap handlers ([9ed8552](https://github.com/nicsuzor/academicOps/commit/9ed85524790b66436ffdab07dcc92af8b7cce3a5))
- **ida-telegram:** rework decision and result cards for in-app resolution ([eef9249](https://github.com/nicsuzor/academicOps/commit/eef92493455e6380ba9d77d80fc0352ce07c088f))
- **ida-telegram:** rework decision and result cards for in-app resolution ([2baa77b](https://github.com/nicsuzor/academicOps/commit/2baa77b203c35d917827331c1dbe134d99b99359))
- **reify:** add component-task appendix to reify output for composite workflows ([b5c1069](https://github.com/nicsuzor/academicOps/commit/b5c1069b8780a8b11a4dd17489d9997977f2c240))
- **reify:** add component-task appendix to reify output for composite workflows ([5dc8002](https://github.com/nicsuzor/academicOps/commit/5dc8002afa6e8160318ba4e913b4da4813d1fe10))

## [0.10.15](https://github.com/nicsuzor/academicOps/compare/v0.10.14...v0.10.15) (2026-10-13)

### Features

- **ida-telegram:** implement Telegram channel plugin and Mini App ([550984b](https://github.com/nicsuzor/academicOps/commit/550984b872382ab3cdfa37d17f968db1ed1df396))
- **ida-telegram:** implement Telegram channel plugin and Mini App ([e7ef541](https://github.com/nicsuzor/academicOps/commit/e7ef541f876463db927c59410c036e12f2e5d29f))

### Bug Fixes

- **ida-telegram:** run ask-user-question hook under node ([ea5cde5](https://github.com/nicsuzor/academicOps/commit/ea5cde558d864c96ef186b01acf28be6cf0f3ec5))
- **ida-telegram:** update manifest hooks command to node ([246f443](https://github.com/nicsuzor/academicOps/commit/246f443d51b570f2077e91bbfa2f0bb628d24b6d))

## [0.10.14](https://github.com/nicsuzor/academicOps/compare/v0.10.13...v0.10.14) (2026-10-13)

### Features

- **ida:** add wf-reconcile universal workflow template to workflow-library (aops_wf_reconcile_workflow) ([4a7d3ae](https://github.com/nicsuzor/academicOps/commit/4a7d3aea3aaadf6bae0d970f11c7051761b47f8b))
- **ida:** add wf-reconcile universal workflow template to workflow-library (aops_wf_reconcile_workflow) ([e1112ac](https://github.com/nicsuzor/academicOps/commit/e1112ac36024a6449d07dc825b17e7177f0501dc))
- **ida:** fold gather into reconcile and replace morning-decisions with decide ([6080ad6](https://github.com/nicsuzor/academicOps/commit/6080ad67e35f040b62bcdd8a15cf4273cd5d662b))
- **ida:** fold gather into reconcile and replace morning-decisions with decide ([95fd4e1](https://github.com/nicsuzor/academicOps/commit/95fd4e13c867f6b59e84245c18732f2a92931b2c))
- rewrite review lifecycle so reconcile passes move review tasks on ([e6227b9](https://github.com/nicsuzor/academicOps/commit/e6227b9f4a5657536af7d1b9996f8b673717c24e))
- rewrite review lifecycle so reconcile passes move review tasks on ([616f9bf](https://github.com/nicsuzor/academicOps/commit/616f9bfadc59a5fa081fb0d4b3e62e6e4b92cbca))
- **verify:** require building image and checking content for container QA ([fe17937](https://github.com/nicsuzor/academicOps/commit/fe1793793ecf0657d568cd42c1b0a73356f817a5))

### Bug Fixes

- **ida:** make UserPromptSubmit PKB search HTTP-only and delete CLI fallback ([86c57ca](https://github.com/nicsuzor/academicOps/commit/86c57cae62878a32274b363ba8a569674ebf7448))
- **ida:** make UserPromptSubmit PKB search HTTP-only and delete CLI fallback ([c8ed829](https://github.com/nicsuzor/academicOps/commit/c8ed8296ec5511323b836698dfec474842e11031))
- **lifecycle:** release complete deliverable as done when dependent follow-up remains ([0fb9249](https://github.com/nicsuzor/academicOps/commit/0fb92497800b9d81b6fdd735b7717dee029ee02b))
- **lifecycle:** release complete deliverable as done when dependent follow-up remains ([0b22ce2](https://github.com/nicsuzor/academicOps/commit/0b22ce24f60590b5fcffae2af9e0befcc8206f43))
- **workflows:** block implementation on approval and enforce one-level-per-hop escalation ([92fdb3c](https://github.com/nicsuzor/academicOps/commit/92fdb3c092bf54f25305bdc644fd640e6ac77ba0))

### Code Refactoring

- **tests:** cut bespoke test machinery and policy assertions per rbg review ([3074b49](https://github.com/nicsuzor/academicOps/commit/3074b49e4ad87ee0d63aa0646d75edcad54d37eb))

### Documentation

- **specs:** correct stale plugins/pkb paths and premise-check spec ([1caa8f8](https://github.com/nicsuzor/academicOps/commit/1caa8f8b185c19e17cc76e3ba54d89b7661afda8))
- **specs:** correct stale plugins/pkb paths and premise-check verdicts/gate ([7d05d78](https://github.com/nicsuzor/academicOps/commit/7d05d7819a0842525f3f6c940e9aed5278dbfa0b))

### Tests

- **ida:** increase subprocess timeout in end-to-end hook dispatch test ([18635d0](https://github.com/nicsuzor/academicOps/commit/18635d0f4031e28c5edfa33bd7f3e7f30a245445))
- **workflows:** add failing test for universal workflow resolution (aops_wf_reconcile_workflow) ([d5f6b00](https://github.com/nicsuzor/academicOps/commit/d5f6b00f1050806b654d6f33e642729e8efccd91))

## [0.10.13](https://github.com/nicsuzor/academicOps/compare/v0.10.12...v0.10.13) (2026-10-13)

### Bug Fixes

- **ida:** forward PKB credentials through launchd; call pkb_search on the CLI path ([12a9835](https://github.com/nicsuzor/academicOps/commit/12a983561e3fa36e24bdcb9b655d8ac55691f9b3))
- **ida:** resolve verify script and project path from hook cwd as absolute paths ([59304db](https://github.com/nicsuzor/academicOps/commit/59304db59f20ec57b2ea32366869d703bf200594))
- **ida:** resolve verify script and project path from hook cwd as absolute paths ([4f76d15](https://github.com/nicsuzor/academicOps/commit/4f76d1565e0d5caf9ae4177744060f223f82e96d))

## [0.10.12](https://github.com/nicsuzor/academicOps/compare/v0.10.11...v0.10.12) (2026-10-12)

### Features

- **skills:** rewrite premise-check as report-argument skill ([86f61a9](https://github.com/nicsuzor/academicOps/commit/86f61a94536ffe1ba21bfefa0cd96783961963cd))
- **skills:** rewrite premise-check as report-argument skill ([d4392c5](https://github.com/nicsuzor/academicOps/commit/d4392c5dec5378fce43a4dd3e101d12580aee8d0))
- **skills:** update agent skills and workflows for settled flow rule ([313c769](https://github.com/nicsuzor/academicOps/commit/313c7692cf309c9f4e27161ea09a942145beed53))
- **skills:** update agent skills for settled flow rule ([143434d](https://github.com/nicsuzor/academicOps/commit/143434d1fec7a8acad2e714bc8693e26cf224393))

### Bug Fixes

- **ida:** restore Nic's quotation and cite session scope in sara agent ([c5c046b](https://github.com/nicsuzor/academicOps/commit/c5c046b19e9dfb903a065568fca73eed8ceb9d9d))
- **ida:** restore Nic's quotation and cite session scope in sara agent ([0548415](https://github.com/nicsuzor/academicOps/commit/05484153cb455238ce5071c7df676b426a8c5494))
- **premise-check:** format example argument to parse clean under argdown ([437ed31](https://github.com/nicsuzor/academicOps/commit/437ed311dc158af81a62b9ea60d148d36de3ef75))

### Code Refactoring

- **skills:** move argument skills to ida and delete claim-ledger ([9f30bcd](https://github.com/nicsuzor/academicOps/commit/9f30bcd28dc7fdcf09f5b5af037559c7e04dc689))

### Documentation

- **ida:** handle harness notices and loop wakeups in premise-check instructions ([73d683c](https://github.com/nicsuzor/academicOps/commit/73d683c7b602acdb8ef817f941a4f3a3ce983a2a))
- **ida:** handle harness notices and loop wakeups in premise-check instructions ([ce928b2](https://github.com/nicsuzor/academicOps/commit/ce928b219942b3f37fdd41ca32d81efdf5f82a02))
- **specs:** update graph-valuation workflow to product grade and settled status ([73b081a](https://github.com/nicsuzor/academicOps/commit/73b081aa0701503719b3696d23b9f653afd20e17))

## [0.10.11](https://github.com/nicsuzor/academicOps/compare/v0.10.10...v0.10.11) (2026-10-12)

### Features

- **ida:** align verdict tokens in persona with premise-check skill ([01ecb28](https://github.com/nicsuzor/academicOps/commit/01ecb286900275b470e8b25d724cd4d477451677))
- **ida:** align verdict tokens in persona with premise-check skill ([10cedf6](https://github.com/nicsuzor/academicOps/commit/10cedf61c0b7a6da5ad79de7d7841eeea1118764))
- **ida:** declare opentelemetry dependencies in plugin template and verify built distributions ([1ae0550](https://github.com/nicsuzor/academicOps/commit/1ae0550f80c523292e39a458af54b21a18ad9e8a))
- **ida:** declare opentelemetry in the ida plugin dependency files ([c809e15](https://github.com/nicsuzor/academicOps/commit/c809e15e8aefce4c0c89390b86fd7127341c8f2b))
- **ida:** remove honesty hook exemption for Ida Prime ([944ec0c](https://github.com/nicsuzor/academicOps/commit/944ec0ca25428d228744e80b1647f09516aa6da2))
- **ida:** remove honesty hook exemption for Ida Prime ([ec2c7fb](https://github.com/nicsuzor/academicOps/commit/ec2c7fbf5e350076e58be6525d00b6724350d22e))
- **premise-check:** add consistency check against claims in context ([ec01da7](https://github.com/nicsuzor/academicOps/commit/ec01da757f848d5dcc494a78fda46a0eb2333c95))
- **premise-check:** add consistency check against claims in context ([717a348](https://github.com/nicsuzor/academicOps/commit/717a348303b9b9927c232bdf1f0237dac3654705))
- **premise-check:** give premise-check verdicts and claims separate short ids ([9df0c4b](https://github.com/nicsuzor/academicOps/commit/9df0c4bd9bff8fdb02eb61f9d4141ee5b3af8796))
- **premise-check:** give premise-check verdicts and claims separate short ids ([f2a1a5a](https://github.com/nicsuzor/academicOps/commit/f2a1a5ae74b1b7eec049d3aade1f95289d5ccbf8))
- **premise-check:** move Ida-only checking rules into premise-check skill ([9d8822c](https://github.com/nicsuzor/academicOps/commit/9d8822c0789fc7b15f1150bf5b9c6ad6a87e6a8c))
- **premise-check:** move Ida-only checking rules into premise-check skill ([826df20](https://github.com/nicsuzor/academicOps/commit/826df2048fbfeece09da0bd7a6b4bbda731850f7))
- **rules:** add no-fallbacks rule for infrastructure errors ([8e52344](https://github.com/nicsuzor/academicOps/commit/8e5234498ef877100389541cab62626531048eb9))
- **rules:** add no-fallbacks rule for infrastructure errors ([ce42f02](https://github.com/nicsuzor/academicOps/commit/ce42f02b832c9a8e36e4e41007468ee8afbb11e1))

### Code Refactoring

- **ida:** reduce Ida Prime to three exclusive duties ([8afaa01](https://github.com/nicsuzor/academicOps/commit/8afaa017c6b9213a28efa71eecf32283bcc6eb54))
- **ida:** reduce Ida Prime to three exclusive duties ([3f09253](https://github.com/nicsuzor/academicOps/commit/3f09253672c26c16e6ecbbd00b6be1525985f048))
- **ida:** separate general Ida from Ida Prime in ida plugin ([8f69307](https://github.com/nicsuzor/academicOps/commit/8f69307da0bef099e733e3da322fb5c7416713e3))
- **ida:** separate general Ida from Ida Prime in ida plugin ([a4c1c10](https://github.com/nicsuzor/academicOps/commit/a4c1c10b37991d9d24b4c959d90db4ddbaf63457))

### Documentation

- **polecat:** document real-time stream-json and sessions mount observability ([e49dd49](https://github.com/nicsuzor/academicOps/commit/e49dd4986ccf0c5a6dba18cab30bcd8e7459ad6d))
- **polecat:** document real-time stream-json and sessions mount observability ([acf2b97](https://github.com/nicsuzor/academicOps/commit/acf2b972edda4626af6c6a8d6b5eadaf1af96893))
- **specs:** tools:diagram -- drawing PKB graphs in Excalidraw (draft) ([6c44354](https://github.com/nicsuzor/academicOps/commit/6c4435408bcf74f7cd9f0f0cb8500aba2c0e2525))

## [0.10.10](https://github.com/nicsuzor/academicOps/compare/v0.10.9...v0.10.10) (2026-10-10)

### Features

- **diagram:** document connect limitation, boundary trim, and arrow binding schema ([418d2d0](https://github.com/nicsuzor/academicOps/commit/418d2d00fee9b504f5a2406501ec0394f914242a))
- **diagram:** require faithful SVG/PNG render and visual QA step ([63ac7ff](https://github.com/nicsuzor/academicOps/commit/63ac7ffbf076e880994f9dd3603f10bf4e3c4c00))
- **diagram:** require faithful SVG/PNG render and visual QA step ([f0583ec](https://github.com/nicsuzor/academicOps/commit/f0583ecd4aff9c800b6ccef5c2cf1a0c2fcae2d0))
- **diagram:** require mem&gt;=v0.3.101 and cut boundary-trim and reindex workarounds ([544e0c9](https://github.com/nicsuzor/academicOps/commit/544e0c9c49f7d112f0b2d864f22339abb75af0bd)), closes [#2762](https://github.com/nicsuzor/academicOps/issues/2762)
- **diagram:** validate fractional index keys and document add-node/connect defect ([b1f478f](https://github.com/nicsuzor/academicOps/commit/b1f478f0a25fca55fab3238cdd6db039daa04695))
- **ida:** add morning-decisions skill for walking through decisions one card at a time ([5218dba](https://github.com/nicsuzor/academicOps/commit/5218dba5d29ca64f2fd4df42a9487a68bfaad375))
- **ida:** add morning-decisions skill for walking through decisions one card at a time ([9e23ee9](https://github.com/nicsuzor/academicOps/commit/9e23ee98ef2b41e75af571b74f36f545374e0338))
- **ida:** add thinking-with-the-user register beside briefing on returned work ([329b29e](https://github.com/nicsuzor/academicOps/commit/329b29ea3927e90dcd99f0ed58ccb6d30e75980f))
- **ida:** add thinking-with-the-user register beside briefing on returned work ([a8d97fd](https://github.com/nicsuzor/academicOps/commit/a8d97fd9f46fd13fd3fe18c7dc75a25a95862feb))
- **ida:** auto-hydrate user prompts, unwrap channel envelopes, and skip peer reports ([051ccd0](https://github.com/nicsuzor/academicOps/commit/051ccd0088092e07009691e7e20b99432f0b1fb2))
- **ida:** auto-hydrate user prompts, unwrap channel envelopes, and skip peer reports ([05f91bf](https://github.com/nicsuzor/academicOps/commit/05f91bf91fd475daf5ac366ac1a74b7d26fdca17))
- **ida:** name armed premise reports by short id and validate on verdict ([838ebd3](https://github.com/nicsuzor/academicOps/commit/838ebd3b55f43b7db0bd75a80f1f60d5820a8228))
- **ida:** name armed premise reports by short id and validate on verdict ([7a69dde](https://github.com/nicsuzor/academicOps/commit/7a69dded45803aa70998ee6566bab1cd9af46f04))
- **ida:** write shared CORE.md listing agent roles and project repo registry ([0676b17](https://github.com/nicsuzor/academicOps/commit/0676b17e5d0c152d6798504481344ae1d596b01c))
- **ida:** write shared CORE.md listing agent roles and project repo registry ([aa85543](https://github.com/nicsuzor/academicOps/commit/aa8554381003e8676d28f2cb4aaa83546ab874dd))
- **instruction-text:** replace verbatim-relay rules with recomposed asks and message-id citations ([e07f7ba](https://github.com/nicsuzor/academicOps/commit/e07f7bad489e7ae74e720b43145e98d0c1be1aee))
- **instruction-text:** replace verbatim-relay rules with recomposed asks and message-id citations ([4bb4391](https://github.com/nicsuzor/academicOps/commit/4bb439194e10837f2867daffbe636005a023e014))
- **instructions:** remove proactive helpfulness drivers and emphasise eagerness axiom ([2f4dbb0](https://github.com/nicsuzor/academicOps/commit/2f4dbb0700cdf9310676072bfc6012afb57eec75))
- **instructions:** remove proactive helpfulness drivers and emphasise eagerness axiom ([ada7f85](https://github.com/nicsuzor/academicOps/commit/ada7f855914ad47c65bc3499ff5648c9cf47628c))
- **premise-check:** clear premise check gate with 3 required elements and runnable command ([#2829](https://github.com/nicsuzor/academicOps/issues/2829)) ([bb37030](https://github.com/nicsuzor/academicOps/commit/bb37030ac870a720a2c454493e59a36e76a1c897))
- **premise-check:** require relayed directions to cite user authority and check derivation ([102eff8](https://github.com/nicsuzor/academicOps/commit/102eff88f06ff93629d569425b9a67e2d34a0bbf))
- **premise-check:** require relayed directions to cite user authority and check derivation ([39c4961](https://github.com/nicsuzor/academicOps/commit/39c4961c144720c95403b16d7c38d8da6c95e0c5))
- **settings:** single owner for session startup settings and session-scoped git isolation ([bd244b8](https://github.com/nicsuzor/academicOps/commit/bd244b8480814719c111a0c36bd107670ba2493a))
- **settings:** single owner for session startup settings and session-scoped git isolation ([6d25b38](https://github.com/nicsuzor/academicOps/commit/6d25b3849bc7e89d287acb91af9cb95ba729be42))
- **settings:** source session gitconfig path from AOPS_GIT_CONFIG_GLOBAL ([d29c0a5](https://github.com/nicsuzor/academicOps/commit/d29c0a50f89bf41bbd286fb4e58215e835353a89))
- **workflow:** require direct evidence before ticking acceptance criteria ([71b8b13](https://github.com/nicsuzor/academicOps/commit/71b8b13ca72d5a30daa42fa5951b6fb3528d7f08))
- **workflow:** require direct evidence before ticking acceptance criteria ([c53a176](https://github.com/nicsuzor/academicOps/commit/c53a176942cfc27eef9c05b009b9093c60f16435))
- **workflows:** compose rbg as a review step in interactive workflows ([97fb434](https://github.com/nicsuzor/academicOps/commit/97fb434cc887305fcfb98c10c112789695590500))
- **workflows:** compose rbg as review step in interactive workflows ([515e3c0](https://github.com/nicsuzor/academicOps/commit/515e3c092be0b8de433263b1f16c105862a3938f))

### Bug Fixes

- **diagram:** describe screenshot as a geometry render; drop task-id provenance ([9be80be](https://github.com/nicsuzor/academicOps/commit/9be80be642a1dd4cfa5edf87a3daa0a6e56993fc))
- **gather:** bring decisions as options and costs, not an unasked recommendation ([1b78543](https://github.com/nicsuzor/academicOps/commit/1b78543c49ba69d97d95879b119589e7e2fb5697))
- **ida:** PKB hook takes headers from env only, bounds HTTP search by timeout, no unauthenticated retry ([f08c4b4](https://github.com/nicsuzor/academicOps/commit/f08c4b4a67a09ec8011cc46a3718dbb8109481c8))
- **ida:** release done or partial by default; review only for Nic-only decisions ([#2825](https://github.com/nicsuzor/academicOps/issues/2825)) ([32b926d](https://github.com/nicsuzor/academicOps/commit/32b926d8772613aacd32fd637410b0ce7988cd44))
- **ida:** remove redundant YAML registry block to enforce single format in CORE.md ([3d54c60](https://github.com/nicsuzor/academicOps/commit/3d54c60f025e139a631e685d9e87bec49988ef99))
- **ida:** state Nic's rule on fixing defects; replace lines contradicting eagerness ([c3b6597](https://github.com/nicsuzor/academicOps/commit/c3b65977014363c5af18a5d5f03af70b284dfe24))
- **ida:** state the eagerness rule once per scope; keep the option-fit constraint ([72119f5](https://github.com/nicsuzor/academicOps/commit/72119f58e439c2a2abf194bf57a6afe8e22b97ae))
- **ida:** tracer emits subagent LLM spans and labels subagent spans with the subagent ([#2823](https://github.com/nicsuzor/academicOps/issues/2823)) ([5b55e2a](https://github.com/nicsuzor/academicOps/commit/5b55e2a4fca690a08c1548378574a58716e23f91))
- **reconcile:** exempt principal closures from worker completion receipts ([#2840](https://github.com/nicsuzor/academicOps/issues/2840)) ([05581aa](https://github.com/nicsuzor/academicOps/commit/05581aaa444c557c539771b896d60d506dd4b925))
- **reconcile:** exempt principal closures from worker completion receipts ([#2840](https://github.com/nicsuzor/academicOps/issues/2840)) ([661dfe0](https://github.com/nicsuzor/academicOps/commit/661dfe0f309fc47da6f70132254c7e0e555fe85b))
- **review:** remove prohibited wording test and align reconcile status rules ([#2840](https://github.com/nicsuzor/academicOps/issues/2840)) ([bd462d6](https://github.com/nicsuzor/academicOps/commit/bd462d62697dbde0d19518e5304e6251cbd941b1))
- **tracer:** match tool_input in _find_tool_use_id to avoid Agent span collisions ([9c1c16e](https://github.com/nicsuzor/academicOps/commit/9c1c16e7df8e067d702b16bb4849bd40c8e75ab7))
- **tracer:** match tool_input in _find_tool_use_id to avoid Agent span collisions ([0ab2b0f](https://github.com/nicsuzor/academicOps/commit/0ab2b0f3194b5c5cb647467613c4228396f88c72))
- **wf-design-conversation:** point to the diagram skill instead of restating its checks ([5447f4a](https://github.com/nicsuzor/academicOps/commit/5447f4a1ddbeb0d8d32e8643e4a3e64936c43cfc))
- **wf-handover:** drop the resume pointer from the user summary ([8dc09bc](https://github.com/nicsuzor/academicOps/commit/8dc09bcb996e749a781413659408b3e3ff743c9b))
- **workflows:** remove uncommissioned forwarder spec per proportionate axiom ([9e8e7a4](https://github.com/nicsuzor/academicOps/commit/9e8e7a45369f506a463c23c70dc0efb27a32e165))
- **workflows:** require reviewer that changes code to hand off for independent review ([534a7f2](https://github.com/nicsuzor/academicOps/commit/534a7f2e252369def31cb319a62fe746cb3ed1c3))
- **workflows:** require reviewer that changes code to hand off for independent review ([e6af3d4](https://github.com/nicsuzor/academicOps/commit/e6af3d41654aa5a6e70e620cb2dd8d24f621fee1))
- **workflows:** state review stages as contract expectations per runtime composition rule ([3dfeb48](https://github.com/nicsuzor/academicOps/commit/3dfeb484ab07658365e7722a3f214ee04ee639d6))

### Documentation

- **ida:** add proportionality test to premise-check skill ([8fc12ad](https://github.com/nicsuzor/academicOps/commit/8fc12addf68620f6d52b9258443b1a0571a6ba98))
- **ida:** add proportionality test to premise-check skill ([09e3453](https://github.com/nicsuzor/academicOps/commit/09e3453ef642106b1b3b0db5ad31340a979a1846))
- **ida:** make premise-check proportionality operative ([d6e272a](https://github.com/nicsuzor/academicOps/commit/d6e272aff5a7ecf368a21378edf3cd384ebf473c))
- **specs:** document prompt hydration mechanics and peer report gate triggers ([6fb7865](https://github.com/nicsuzor/academicOps/commit/6fb7865dec09bf682117d4448e9ef1323acb26c6))
- **specs:** graph valuation -- skills and agent logic for the flow rule (draft) ([#2787](https://github.com/nicsuzor/academicOps/issues/2787)) ([e694aee](https://github.com/nicsuzor/academicOps/commit/e694aeea2969c65e9d7501a5e070b1fb12779ce2))
- **specs:** start ENFORCEMENT-MAP empty with 18 current axioms ([cc03c35](https://github.com/nicsuzor/academicOps/commit/cc03c3526103d8556b429c4faa12b8b6e02ab49a))
- **specs:** start ENFORCEMENT-MAP empty with 18 current axioms ([ce17089](https://github.com/nicsuzor/academicOps/commit/ce170894c9559c7f5895f96715403003d3b886c1))
- state PKB rules inline instead of citing instance-specific notes ([#2760](https://github.com/nicsuzor/academicOps/issues/2760)) ([c276681](https://github.com/nicsuzor/academicOps/commit/c2766813dbdafa1c0d283e63f05c7861d74d8f7b))

### Tests

- **ida:** add regression tests for user prompt hydration, channel unwrapping, and peer report skipping ([b41afd9](https://github.com/nicsuzor/academicOps/commit/b41afd90ede10639b138d7459ceee3baa442b9cd))

## [0.10.9](https://github.com/nicsuzor/academicOps/compare/v0.10.8...v0.10.9) (2026-10-08)

### Bug Fixes

- **ida:** tracer session id, tool-span redaction, turn numbers, and Arize-only spans ([#2818](https://github.com/nicsuzor/academicOps/issues/2818)) ([b34ab30](https://github.com/nicsuzor/academicOps/commit/b34ab306046021d1d32189d7280c3c9a6f5873de))
- **instructions:** root-cause the recurring flaws from the [#2792](https://github.com/nicsuzor/academicOps/issues/2792) review ([1025f20](https://github.com/nicsuzor/academicOps/commit/1025f20c00cae8bc0ef24db2ebf189b8d7487cb7))
- **tracer:** keep LLM spans when queued prompts arrive as one turn ([#2820](https://github.com/nicsuzor/academicOps/issues/2820)) ([d64154b](https://github.com/nicsuzor/academicOps/commit/d64154b3e26a7306811d3c5e67089d96b0a3e695))
- **tracer:** real LLM usage, timing, message id and tool nesting ([#2816](https://github.com/nicsuzor/academicOps/issues/2816)) ([f19b4f7](https://github.com/nicsuzor/academicOps/commit/f19b4f7c827b633fb264acc31c15cfe2a51bf11b))

### Tests

- **tracer:** Agent spans driven through a real transcript form no parent cycle ([#2821](https://github.com/nicsuzor/academicOps/issues/2821)) ([435106a](https://github.com/nicsuzor/academicOps/commit/435106aff08b9b1a9d64cee5f27c117a783e6b5b))
- **tracer:** thinking + text + tool_use sharing one usage count completion once ([#2822](https://github.com/nicsuzor/academicOps/issues/2822)) ([abe6a47](https://github.com/nicsuzor/academicOps/commit/abe6a47195341172c7248f97848b9bef5b7b2270))

## [0.10.8](https://github.com/nicsuzor/academicOps/compare/v0.10.7...v0.10.8) (2026-10-08)

### Features

- **ci:** no Access token means no tracer hooks ([a3c9ca1](https://github.com/nicsuzor/academicOps/commit/a3c9ca19beef801923f20e7e56a5cccfbf29c6a4))
- **ci:** scripts/ci_otel_hooks.py writes tracer hooks for claude-code-action ([39bd130](https://github.com/nicsuzor/academicOps/commit/39bd1309ae6a2fcf6f626625ccabde0813f4e10f))
- **ida:** consolidate local Ida instruction amendments into the plugin ([e1a5b98](https://github.com/nicsuzor/academicOps/commit/e1a5b98120efe28abc592f803238cf73344bee9d))
- **ida:** consolidate the ida repo's local instruction amendments into the plugin (aops_6f734d6a) ([0ce94c6](https://github.com/nicsuzor/academicOps/commit/0ce94c6ec21568b7ba1701b13c5bfcf132956d7e))
- **ida:** premise check skips the user's messages, gates sara, records PASS/REVISE/FAIL + reason ([35b0910](https://github.com/nicsuzor/academicOps/commit/35b09103bc5ec1189068c087526687e5984f6a29))
- **ida:** stamp tracer spans with the GitHub Actions run they came from ([2abbeaf](https://github.com/nicsuzor/academicOps/commit/2abbeaf3f13b84544c3cfe2d66f151dc788dee77))
- **ida:** telegram channel skill carries Prime's format rules ([f80c420](https://github.com/nicsuzor/academicOps/commit/f80c420606b38190e2a6b4082e9a842ae6c30b3c))
- **ida:** telegram channel skill carries Prime's format rules (aops_5a134574) ([51c9a6b](https://github.com/nicsuzor/academicOps/commit/51c9a6bb2e7b274b3fc8908624677b271c6e2f2d))
- **ida:** telegram skill carries Prime's reaction states (aops_be30ea94) ([e1eef3a](https://github.com/nicsuzor/academicOps/commit/e1eef3aa832b5665abb8a7bd74b5fcef4d58c1e4))
- **ida:** telegram skill carries Prime's reaction states (aops_be30ea94) ([81efcb3](https://github.com/nicsuzor/academicOps/commit/81efcb330e95773e4505212658840cb47de6697e))

### Bug Fixes

- **ida:** persona checks its own explanations; tool claims need an upstream source ([4ff8612](https://github.com/nicsuzor/academicOps/commit/4ff8612132e714fe96f705a5119b46c4356c9396))
- **ida:** persona checks its own explanations; tool claims need an upstream source (aops_419e7602) ([54b99c4](https://github.com/nicsuzor/academicOps/commit/54b99c460b0adac68511f871e56db8196d8edaa7))
- **ida:** sara skips the honesty fallback like ida, so the hearsay reminder is delivered ([ef36138](https://github.com/nicsuzor/academicOps/commit/ef36138203a6e445bb14014df075ca905641d364))
- **instructions:** why [#2788](https://github.com/nicsuzor/academicOps/issues/2788) was over-engineered and why review didn't reject it ([1c315c2](https://github.com/nicsuzor/academicOps/commit/1c315c2e7dcbd21ac17153bd7c7b927a3b447f93))

### Code Refactoring

- **reconcile:** split into a supervisor check and a scheduled sweep ([829afd6](https://github.com/nicsuzor/academicOps/commit/829afd60ad7bf54512cd0a5e1c757add1fc48a61))

### Documentation

- **ida:** premise-check checks form against the ask; ida/sara split; no added gates ([579a6ea](https://github.com/nicsuzor/academicOps/commit/579a6ea9fa2388d2c519ca9c6681cd6ef757954b))

### CI/CD

- trace every claude-code-action job to Phoenix ([ab688aa](https://github.com/nicsuzor/academicOps/commit/ab688aa6a2077adfe60977e46357cdfafdb0a0b1))
- trace GitHub Actions Claude Code sessions to Phoenix ([71c5546](https://github.com/nicsuzor/academicOps/commit/71c55464959f85ee965a11410195dd3a13aea0c4))

### Tests

- every claude-code-action job is traced; no Access token, no hooks (failing) ([239b557](https://github.com/nicsuzor/academicOps/commit/239b557c37c1361675f0068deb7be71bfde8a9b0))
- GitHub Actions agent runs trace to Phoenix (failing) ([dfed125](https://github.com/nicsuzor/academicOps/commit/dfed1255f8d09f41d7145fb3fb030ba51885692f))
- **ida:** premise check ignores the user's messages, gates sara, takes token+reason verdicts (red) ([567a7ad](https://github.com/nicsuzor/academicOps/commit/567a7ada8888d34daa273365d03d7e737b400d3a))

## [0.10.7](https://github.com/nicsuzor/academicOps/compare/v0.10.6...v0.10.7) (2026-10-07)

### Features

- **diagram:** make pkb-excalidraw the preferred Excalidraw mode ([f63c233](https://github.com/nicsuzor/academicOps/commit/f63c2338215713aa12dc64794561f66a22afe668))
- **diagram:** make pkb-excalidraw the preferred Excalidraw mode ([c3491bd](https://github.com/nicsuzor/academicOps/commit/c3491bdc91db8156516012faf5e4ac272f1035c7))
- **enforcement:** claim-and-evidence report format and honesty contract ([82d3453](https://github.com/nicsuzor/academicOps/commit/82d3453e291bcaf008ebf6031d37abe7462f885f))
- **enforcement:** claim-and-evidence report format and honesty contract ([1abb135](https://github.com/nicsuzor/academicOps/commit/1abb1356b70cf6dbfada40c8569f6a50f6214b03))
- **ida:** name status owners and make /reconcile set each task's status ([f1b1748](https://github.com/nicsuzor/academicOps/commit/f1b1748c27e4c136efe176be11fc78ed1cb0f4af))
- **ida:** name status owners and make /reconcile set each task's status ([7f90a6d](https://github.com/nicsuzor/academicOps/commit/7f90a6d13be020765afd7a514c9ba6f140e2f2aa))
- **ida:** split /dispatch into /reify (pauli) and /dispatch (start polecats) ([cf355d8](https://github.com/nicsuzor/academicOps/commit/cf355d8001637643f4a33e4ceb5c0e2a3492467d))
- **ida:** split /dispatch into /reify (pauli) and /dispatch (start polecats) ([47be1ff](https://github.com/nicsuzor/academicOps/commit/47be1ffe22fe1af210157763f52c7b603260e902))
- **pkb:** update hydrate pkb hook to use cli mcp interface ([cd171dc](https://github.com/nicsuzor/academicOps/commit/cd171dc449ffeaa35fb3fba17b7e39caf6a505f2))
- **pkb:** update hydrate pkb hook to use cli mcp interface ([6ba5f9d](https://github.com/nicsuzor/academicOps/commit/6ba5f9d62e157911bc7b0a32ba2d1d7e30233a0a))
- **reconcile:** ensure every unfinished piece of work has a next task ([4d66469](https://github.com/nicsuzor/academicOps/commit/4d66469058626e1991549c131a1409c0d6cfe4bf))
- **reconcile:** ensure every unfinished piece of work has a next task ([b73b207](https://github.com/nicsuzor/academicOps/commit/b73b20759738e8144a5f7869c65fb4918d7f61d6))
- **tools:** add argument-extraction skill emitting Argdown ([f6ce5ba](https://github.com/nicsuzor/academicOps/commit/f6ce5bab484fed5c5f7ed61fe40d38535f9f9511))
- **tools:** add argument-extraction skill emitting parser-valid Argdown ([0d0c4a3](https://github.com/nicsuzor/academicOps/commit/0d0c4a32805bc7f78c876793a21907a178350b06))
- **tools:** add unit-of-analysis guidance to analyst skill ([#2755](https://github.com/nicsuzor/academicOps/issues/2755)) ([c26b6ff](https://github.com/nicsuzor/academicOps/commit/c26b6ff42f86480d624824fbee0aa624f4b2426c))
- **workflow-library:** add wf-code-task-base ([ed5ef62](https://github.com/nicsuzor/academicOps/commit/ed5ef62cd5498c8828e250163cf06104d02e5758))
- **workflow-library:** add wf-code-task-base, a code alternative to the general task base ([e217d06](https://github.com/nicsuzor/academicOps/commit/e217d066954c25ac3c824fd24023c59853c98173))

### Bug Fixes

- **argument-extraction:** address review feedback on modern phrasing, workflow decoupling, and bounded validation ([5da32bd](https://github.com/nicsuzor/academicOps/commit/5da32bd3025cbd80b0c38cd54c7c01da335c3c98))
- **axioms:** treat a guard refusal as a halt, never forced past ([e4f49b3](https://github.com/nicsuzor/academicOps/commit/e4f49b3ba7ba3b1cb75578578c516d5cc13cefee))
- **build:** restore marketplace and dist variables in Makefile ([eaf8552](https://github.com/nicsuzor/academicOps/commit/eaf8552f830020bf1eb37e047e6a2a524cc7763e))
- **dispatch:** compose workflow-template steps instead of invoking templates ([7fca631](https://github.com/nicsuzor/academicOps/commit/7fca631b8a35fc06dcd3e2aeaa25a85245ea5ae5))
- **dispatch:** compose workflow-template steps instead of invoking templates ([eef7c03](https://github.com/nicsuzor/academicOps/commit/eef7c03388d5d5a98ac9c8fea30e188cf656ac3c))
- **enforcement:** parser-compliant Argdown claim ledger template and syntax rules ([d79dd1b](https://github.com/nicsuzor/academicOps/commit/d79dd1b19870cdadda445732b5caeac643bacc6d))
- **enforcement:** relax argdown parser constraints for qualitative claims ([3e7d9f0](https://github.com/nicsuzor/academicOps/commit/3e7d9f08aae727b6fcfeccb279a0d1b0bcc0c5e4))
- **ida:** export OTel spans through HTTPS_PROXY ([1845f51](https://github.com/nicsuzor/academicOps/commit/1845f51bbe0b5bf10528fca62ff1faac00af15f9))
- **ida:** export OTel spans through HTTPS_PROXY ([1303718](https://github.com/nicsuzor/academicOps/commit/1303718215e831dd19422c6d1d986e372a622c49))
- **ida:** refine repo targeting, remove keystrokes, and allow /learn fallback without traces ([2bd6574](https://github.com/nicsuzor/academicOps/commit/2bd65742a7f429a8ff4698082b3c360d2c00390f))
- **ida:** skills name the repo on gh calls instead of relying on a checkout ([94761ca](https://github.com/nicsuzor/academicOps/commit/94761ca4fd32656f3975c9502b453efd0dabd039))
- **ida:** skills name the repo on gh calls instead of relying on a checkout ([74474ba](https://github.com/nicsuzor/academicOps/commit/74474baba8d3f35a19faaa4c57081bdee733ac7e))
- **reconcile:** fix queueing of active tasks, add orphaned in_progress, remove rationale ([a3c15e3](https://github.com/nicsuzor/academicOps/commit/a3c15e3345acb432582e1c1506d69637ec31abeb))
- **skills:** remove named agents from agy, restore strategic-review TypeNames and pauli pointer ([ca78693](https://github.com/nicsuzor/academicOps/commit/ca78693a72fa1b56e7327d6255ef62035a062071))
- **strategic-review:** use relative path to strategize skill ([c678208](https://github.com/nicsuzor/academicOps/commit/c678208e54661ed25cfd131274824369e9a15baa))
- **telemetry:** route test otel spans to test project and resolve default projects ([97ec18c](https://github.com/nicsuzor/academicOps/commit/97ec18c3b0db92d799229d6d4c28b4d1115a174f))
- **telemetry:** route test otel spans to test project and resolve default projects ([e6c3a1c](https://github.com/nicsuzor/academicOps/commit/e6c3a1c07ca0985462966d66a8293400ff0ee0fb))
- **tracer:** never emit Agent spans whose parent links form a loop ([959fdba](https://github.com/nicsuzor/academicOps/commit/959fdbad9bf50e1cd76950ec84a1e7a3d2d1efc8))
- **tracer:** never emit Agent spans whose parent links form a loop ([db77db8](https://github.com/nicsuzor/academicOps/commit/db77db8d9a2c82aebff4da7dc1d74777c6071f7a))
- **tracer:** report OTLP export outcome instead of assuming success ([5c9d2f3](https://github.com/nicsuzor/academicOps/commit/5c9d2f3f1be5e83fe62033a1c0005d5231d011ef))
- **tracer:** report OTLP export outcome instead of assuming success ([9f02407](https://github.com/nicsuzor/academicOps/commit/9f0240738b0acb11b92dfac9cb50d98b5cb3c0f7))

### Code Refactoring

- **enforcement:** rewrite evidence and report-verification specs with native Argdown and qualitative assessment ([e49f1a0](https://github.com/nicsuzor/academicOps/commit/e49f1a08c5bc1ef60f852349d303180dd01158d6))
- **ida:** move /dispatch's composition steps to a /reify skill ([6add575](https://github.com/nicsuzor/academicOps/commit/6add5751024133012d2aa22cd052b9876496fe08))

### Documentation

- **pauli:** own graph upkeep unasked and decline interference ([2053051](https://github.com/nicsuzor/academicOps/commit/20530514cb0a8ee7cc56b5b4af380537151a0671))
- **pauli:** own graph upkeep unasked and decline interference ([965cba2](https://github.com/nicsuzor/academicOps/commit/965cba22ad81ba2a6fda3ff9cb95fc41b53500d6))
- **polecat:** add spec for observability across dispatch surfaces ([66cf021](https://github.com/nicsuzor/academicOps/commit/66cf021dbbcfb6ee6e16dbc52f2090b3e1b8e32f))
- **polecat:** add spec for observability across dispatch surfaces ([b2591db](https://github.com/nicsuzor/academicOps/commit/b2591dbe9502d56f1600f80e36a3bd64900793a7))
- **polecat:** document concurrent agy log tailing alongside stream-json ([70fa402](https://github.com/nicsuzor/academicOps/commit/70fa402461e16eb0bc536f903b2420dc25ef3550))

### Tests

- **ida:** match hook wiring after honesty/quiet hooks were unwired ([16c22b0](https://github.com/nicsuzor/academicOps/commit/16c22b0f4343ed8413af91561c4eff5be8ebd661))
- **ida:** match hook wiring after honesty/quiet hooks were unwired (aops_26ccb091) ([bc0afcc](https://github.com/nicsuzor/academicOps/commit/bc0afcc9ad413536e58adfe913d0bc3591d58395))
- **pkb:** patch PKB_MCP_URL in unit tests and restore AOPS_OFFLINE ([fcfca09](https://github.com/nicsuzor/academicOps/commit/fcfca098e487e743ab07ccf4a4d433acd462b7cd))

### Miscellaneous

- depersonalise prose; remove host paths and local-infrastructure references ([2d58e2a](https://github.com/nicsuzor/academicOps/commit/2d58e2aca181330c48637b4d1d58dc96a091ea86))
- remove host paths and local-infrastructure references ([7034d15](https://github.com/nicsuzor/academicOps/commit/7034d159559aa9bef7b0c8982fd396c5fd9406dc))
- replace personal references to Nic with 'the user' in public code ([a455c55](https://github.com/nicsuzor/academicOps/commit/a455c55e74fcf211a860148611aac856822b2843))
- **rulesets:** dev merges on green; main requires Nic's review ([6df1cf7](https://github.com/nicsuzor/academicOps/commit/6df1cf798bbe2b690b4a4c04f76ffc71f6e09125))
- **rulesets:** dev merges on green; main requires Nic's review ([8fab659](https://github.com/nicsuzor/academicOps/commit/8fab659e802ea58425f657d21684c5b51ff3d72d))

## [0.10.6](https://github.com/nicsuzor/academicOps/compare/v0.10.5...v0.10.6) (2026-10-03)

### Features

- **ida:** apply honesty and quiet checks on PreToolUse for channel replies ([952d171](https://github.com/nicsuzor/academicOps/commit/952d171429a05024b2f0c49c46f50f4386bca6db))
- **ida:** apply honesty and quiet checks on PreToolUse for channel replies ([9827419](https://github.com/nicsuzor/academicOps/commit/9827419402d39678de061a2f76bceb43e198a10e))

### Documentation

- **polecat:** update spec references to reflect CLI removal ([b265956](https://github.com/nicsuzor/academicOps/commit/b2659564dec7a351fc0b37f42af6efec4a33237d))
- remove references to deleted polecat modules in docstrings ([4b0e263](https://github.com/nicsuzor/academicOps/commit/4b0e263d2afcd865a595da98bfa403e97091b3c5))

### Miscellaneous

- remove Dockerfile, polecat scripts, and Docker build instructions ([c45f171](https://github.com/nicsuzor/academicOps/commit/c45f171056a047c60d4f2a99da110b04ce87ba6a))
- remove Dockerfile, polecat scripts, and Docker build instructions ([6ac1380](https://github.com/nicsuzor/academicOps/commit/6ac1380b857ff7e90f3d13bd536b259c801ee93a))

## [0.10.5](https://github.com/nicsuzor/academicOps/compare/v0.10.4...v0.10.5) (2026-10-03)

### Bug Fixes

- **workflow-library:** resolve universal templates to installed plugin copy ([dcaf8d5](https://github.com/nicsuzor/academicOps/commit/dcaf8d5e71033d72d5f3950b1dd32c631445ce5f))
- **workflow-library:** use ${CLAUDE_SKILL_DIR} for universal template resolution ([54c82e4](https://github.com/nicsuzor/academicOps/commit/54c82e47ef4273bb3c68af2623ce26b4de44c95d))

## [0.10.4](https://github.com/nicsuzor/academicOps/compare/v0.10.3...v0.10.4) (2026-10-02)

### Features

- **hooks:** export full text telemetry spans ([#2697](https://github.com/nicsuzor/academicOps/issues/2697)) ([4cb0a3c](https://github.com/nicsuzor/academicOps/commit/4cb0a3c35607467c484cd7c8f9eff8529f69148c))
- **hooks:** export full text telemetry spans and redact secrets ([b364905](https://github.com/nicsuzor/academicOps/commit/b364905819c1b35e2fe320d9965a6ff5a326c3d7))
- **hooks:** turn on automatic PKB hydration on UserPromptSubmit ([75944e8](https://github.com/nicsuzor/academicOps/commit/75944e83c048713d19cce5b6fea8446942af7056))
- **hooks:** turn on automatic PKB hydration on UserPromptSubmit for Ida ([d3469f2](https://github.com/nicsuzor/academicOps/commit/d3469f2fa17ea43c9baef4a3d817b34361311f09))
- **ida:** add message hard cap to user interaction rules ([79ac678](https://github.com/nicsuzor/academicOps/commit/79ac67852774ca9978ff159f835632f742a804ac))
- **ida:** add message hard cap to user interaction rules ([0788989](https://github.com/nicsuzor/academicOps/commit/07889896cc0ea96a2643e2703b5fd9fa5e9d6548))
- **ida:** extract Gemini token counts from Antigravity payloads into Phoenix traces ([89637dc](https://github.com/nicsuzor/academicOps/commit/89637dc573ad0d02269872edb3f7ad4ffc3c26be))
- **ida:** extract Gemini token counts from Antigravity payloads into Phoenix traces ([9dd6317](https://github.com/nicsuzor/academicOps/commit/9dd63179d1f074d21bdbdd9059cb336b3a5af03c))
- **ida:** re-enable hearsay, honesty and quiet hooks ([dea7044](https://github.com/nicsuzor/academicOps/commit/dea70441ba2bf4b8ad0fde12f0dc528321a3d6ab))
- **ida:** re-enable hearsay, honesty and quiet hooks ([446c894](https://github.com/nicsuzor/academicOps/commit/446c8943572dbf57f6ba3d7d51f788952c971062))

### Bug Fixes

- **debug:** repoint skill at Phoenix via services MCP proxy ([7252a0f](https://github.com/nicsuzor/academicOps/commit/7252a0fab7280d39db7748f13c48aa9fd4ad02db))
- **debug:** repoint skill at Phoenix via services MCP proxy ([adb7669](https://github.com/nicsuzor/academicOps/commit/adb7669ccc07949e10642c766c0ec58a56ef596b))
- **enforcement:** address review fixes for human delivery contract ([f2cf577](https://github.com/nicsuzor/academicOps/commit/f2cf5771303a5b5c65c7b55aa599b8a6da111de3))
- **enforcement:** address round 3 review fixes for human delivery contract ([97bd481](https://github.com/nicsuzor/academicOps/commit/97bd481aa72712cd3befb74c3431dc8803f88db2))
- **enforcement:** address round 4 review fixes for human delivery contract ([3b53573](https://github.com/nicsuzor/academicOps/commit/3b53573831b97b9a8de229f63186c2dc14d283a9))
- **enforcement:** address round 5 review fixes for workers-append rule wording ([3c61384](https://github.com/nicsuzor/academicOps/commit/3c6138476602e2866638e6f9feb4d6c7ae56ec7a))
- **enforcement:** address round 6 review fixes for workers-append rule ([b01e169](https://github.com/nicsuzor/academicOps/commit/b01e16983b5c70ba6d6fe4970bbfe7f902ccd5de))
- **hooks:** accumulate all input messages in agy tracer ([c67a22f](https://github.com/nicsuzor/academicOps/commit/c67a22f9d2373005ed0253f5c69bb5392d424f94))
- **ida:** expand channel reply tools to ask_question, robustify agent_type resolution, record §9 resolutions ([3775979](https://github.com/nicsuzor/academicOps/commit/3775979b9a0102f6d32c6502717251eb3048d59f))
- **ida:** typecheck errors in agy_tracer.py ([6de9982](https://github.com/nicsuzor/academicOps/commit/6de998217271894a36f11882d29c4661e6c89736))
- **ida:** use gender-neutral language in user interaction rules ([5cd8099](https://github.com/nicsuzor/academicOps/commit/5cd80997f62543450c619162390e7fe262182ff4))
- **reconcile:** add remediation clause, clarify review escalation, and update worker pull/reconcile specs ([398e3c3](https://github.com/nicsuzor/academicOps/commit/398e3c39a463a6af4d5965c09555f789a1108395))
- **reconcile:** remove hardcoded agent names to keep reconcile modular per review ([9de33b1](https://github.com/nicsuzor/academicOps/commit/9de33b13f921ee31f12b9dbed93a2115c96736af))
- **reconcile:** report unreadable repositories as unreadable in ida:reconcile ([48899ca](https://github.com/nicsuzor/academicOps/commit/48899ca3b6d611f0356093601965fb30e0fdd6ea))
- **reconcile:** report unreadable repositories as unreadable in ida:reconcile ([428d132](https://github.com/nicsuzor/academicOps/commit/428d13233e331e5631fe8986bc45dc787995311d))

### Code Refactoring

- **dispatch:** bring workflow assembly ordering and scope rules into dispatch ([4d19b63](https://github.com/nicsuzor/academicOps/commit/4d19b632f360cb1f43a61f5cb61ad941b1a3ab48))
- **dispatch:** bring workflow assembly ordering and scope rules into dispatch ([6ea6145](https://github.com/nicsuzor/academicOps/commit/6ea61455f270b250d5a912bfb88d085fe91100de))
- **dispatch:** generalize workflow composition and target version branch ([dc22df1](https://github.com/nicsuzor/academicOps/commit/dc22df1efbc049a89294c465a0404d6bb0ab7a33))
- **reconcile:** make inspection checks modular and execution runner-agnostic ([1409856](https://github.com/nicsuzor/academicOps/commit/1409856fd669ecd82e3c3bee5fbfb0d9587cb27f))
- **reconcile:** modular evidence check, remove merge_ready and reconcile systemd trigger ([7a16d97](https://github.com/nicsuzor/academicOps/commit/7a16d97a812560a5b0efa35be1c9b9786bdff5f4))
- **reconcile:** peer-Ida evidence check, remove merge_ready and reconcile systemd trigger ([77d84af](https://github.com/nicsuzor/academicOps/commit/77d84af274e1e728498c75187d2ef69f307da4a6))

### Documentation

- remove blocked status value from changelog ([2d419f3](https://github.com/nicsuzor/academicOps/commit/2d419f33772fb3dfde7be3793119bc39377a20f6))

### Miscellaneous

- remove all references to blocked status ([a460467](https://github.com/nicsuzor/academicOps/commit/a460467a9572526a0350fa0e25e26c2c5fd30e50))
- remove references to blocked status ([ce4ca6d](https://github.com/nicsuzor/academicOps/commit/ce4ca6dd79e4dfff6a6df936948395109d5ada02))

## [0.10.3](https://github.com/nicsuzor/academicOps/compare/v0.10.2...v0.10.3) (2026-09-28)

### Features

- **workflow-library:** add wf-research-and-implement composite workflow and components ([5456ee6](https://github.com/nicsuzor/academicOps/commit/5456ee6dca265c90ceed527998bfc113a0939cdf))

### Bug Fixes

- **workflow-library:** drop git-history rule and scope/non-goals steps per review ([e3e9bf7](https://github.com/nicsuzor/academicOps/commit/e3e9bf79d9b4bb56f17de7fc6a8871da64a7bc63))
- **workflow-library:** templates state contracts, not neighbours, and end in review at human gates ([39e964a](https://github.com/nicsuzor/academicOps/commit/39e964aeb7d04e42611b4d0218c7fd95ac5c5e31))

## [0.10.2](https://github.com/nicsuzor/academicOps/compare/v0.10.1...v0.10.2) (2026-09-28)

### Bug Fixes

- restore ARCHITECTURE.md, update axioms path to plugins/rbg/axioms, fix pyright ([fc9da64](https://github.com/nicsuzor/academicOps/commit/fc9da64e64d8b953917ec2fbded2eb9a4702b561))

## [0.10.1](https://github.com/nicsuzor/academicOps/compare/v0.10.0...v0.10.1) (2026-09-27)

### Features

- **decompose:** collapse related tasks and merge overlaps before minting ([#2701](https://github.com/nicsuzor/academicOps/issues/2701)) ([31980b2](https://github.com/nicsuzor/academicOps/commit/31980b22ecc95554f334267cbe7b1306e9703770))
- **workflow-library:** add wf-task-base, the base skeleton every pulled task composes onto ([b7166e8](https://github.com/nicsuzor/academicOps/commit/b7166e86ad14ceabbf087b9035d5a55836931974))

## [0.10.0](https://github.com/nicsuzor/academicOps/compare/v0.9.3...v0.10.0) (2026-09-21)

### Features

- agent build variants, polecat runner options, transcript caching, orchestration hooks & skills ([7e33d95](https://github.com/nicsuzor/academicOps/commit/7e33d95490818c4ac31dc460899d74c2cf248551))
- **analyst:** enforce canonical path resolution and ground-truth parity validation ([#1428](https://github.com/nicsuzor/academicOps/issues/1428), [#1429](https://github.com/nicsuzor/academicOps/issues/1429)) ([f4cea8e](https://github.com/nicsuzor/academicOps/commit/f4cea8e5fbfbb372211831c969c9e04e348c17d3))
- **aops:** make q, decompose, and brief skills idempotent ([6ba6a18](https://github.com/nicsuzor/academicOps/commit/6ba6a18804c5c38cf0303d96d9dd9605f4e8ca98))
- **build:** add OpenClaw client adapter and distribution target ([f51cf4f](https://github.com/nicsuzor/academicOps/commit/f51cf4fbffd57897a222030f9853b94e8e28c013))
- **craft:** encode research-adjudicated authoring standard with evidence base ([a40d819](https://github.com/nicsuzor/academicOps/commit/a40d819bc6e712351d10d53204bbce8616e4d972))
- default to james agent and restore --model flag ([ee62631](https://github.com/nicsuzor/academicOps/commit/ee626313b3a1b0d000d848abef5cba95e597f10f))
- **distribution:** add Claude and Gemini marketplace manifests for direct repository distribution ([ed255c3](https://github.com/nicsuzor/academicOps/commit/ed255c308d16a8c6c6177babfbb1e7d61529a7a3))
- **epistemics:** enforce subagent return contract and basis-gated negative claims ([42f6a06](https://github.com/nicsuzor/academicOps/commit/42f6a062514304c3c20038ad54455c77c4a3aca5))
- **epistemics:** enforce subagent return contract and basis-gated negative claims ([6e7a9e6](https://github.com/nicsuzor/academicOps/commit/6e7a9e6058a49c7129765f912db435b8a9cc290f))
- **gates:** implement pre-push/pre-PR task-body mandatory gate (closes [#583](https://github.com/nicsuzor/academicOps/issues/583)) ([c10a6bc](https://github.com/nicsuzor/academicOps/commit/c10a6bc48ccee9b8f9a7f34591886b9a29fe4db1))
- **hooks:** ground UserPromptSubmit in pkb search with fallback ([152d04f](https://github.com/nicsuzor/academicOps/commit/152d04fa2963a23d8831c300a53360657eacc657))
- **hooks:** ground UserPromptSubmit in pkb search with fallback ([9474539](https://github.com/nicsuzor/academicOps/commit/947453933abab30952c4cd83d23685d148e319cc))
- **ida:** document SSH dispatch path for pc, host from POLECAT_HOST ([129f987](https://github.com/nicsuzor/academicOps/commit/129f98794621e54faf9cbe7bbdc75098235434fd))
- **lint:** add no-em-dashes rule and autofix for no-horizontal-rules ([16bd6b1](https://github.com/nicsuzor/academicOps/commit/16bd6b1641c21de96502ffbe56b40f9dfc13e086))
- **orchestrate:** add minimal sara agent definition ([d8daa99](https://github.com/nicsuzor/academicOps/commit/d8daa999e01a647c02632b66adf57ccd1d26fdb0))
- **orchestrate:** add session id, datetime+tz, host, cwd to SessionStart hook ([aea98c1](https://github.com/nicsuzor/academicOps/commit/aea98c19a53c884465b5eff153393a8ddc0fc82d))
- **orchestrate:** add session id, datetime+tz, host, cwd to SessionStart hook ([952990a](https://github.com/nicsuzor/academicOps/commit/952990a2af71e031f91cb669bdbcc3d69b0d16b2))
- **orchestrate:** add session-trace skill for Phoenix span export ([3862271](https://github.com/nicsuzor/academicOps/commit/38622714a4e0ca96a9d4f9815cbfc7fd5cc45352))
- **orchestrate:** forced per-claim OTel verdict script + dispatch gate for Ida ([ebbd415](https://github.com/nicsuzor/academicOps/commit/ebbd4151c9eeeabc34071c90764d01e94e317188))
- **orchestrate:** forced per-claim OTel verdict script + dispatch gate for Ida ([e0f6601](https://github.com/nicsuzor/academicOps/commit/e0f660133effaa1bec4345f06a4cf7ced1faa529))
- **orchestrate:** session-trace skill -- export a session's Phoenix spans as trees, controller view, and contamination report ([e5b160f](https://github.com/nicsuzor/academicOps/commit/e5b160f0a2ee0bc0d0441f0d1741ad8a1384e270))
- **orchestrate:** ship premise check in skill, bake questions, and arm on PostToolBatch ([55d6447](https://github.com/nicsuzor/academicOps/commit/55d6447174b4f266960bcb1e7be8673a36cb3985))
- **orchestration:** codify dispatch notification semantics, branch provenance, and tracking bounds (Closes [#1496](https://github.com/nicsuzor/academicOps/issues/1496)) ([8a8fc53](https://github.com/nicsuzor/academicOps/commit/8a8fc5360fdc310c3a0dd8ef501316e7788a853c))
- **otel:** enrich spans with agent.id, parent.session_id, agent.name, and tool.call_id ([9245854](https://github.com/nicsuzor/academicOps/commit/9245854bbe36b1bf3167b5ffb415175773218c75))
- **pkb,orchestrate:** routine capture floor, pipeline re-cut, academic paper spine, pc timeout convention ([b6b2b33](https://github.com/nicsuzor/academicOps/commit/b6b2b3328f93e6e6fa21abeacb234e42c792edc7))
- **pkb:** add immediate PKB task update obligation to email workflows ([2fab33d](https://github.com/nicsuzor/academicOps/commit/2fab33d33df135d4cd2d7739fe57d7d6fe87b815))
- **pkb:** add immediate PKB task update obligation to email workflows ([3439d31](https://github.com/nicsuzor/academicOps/commit/3439d315bd2c77ce9b84a3c89249917a7d0b6d70))
- **pkb:** land current-state-only doctrine for task and note bodies ([310ab27](https://github.com/nicsuzor/academicOps/commit/310ab278cb0ad942827a8ad434bd120a267a3a1b))
- **pkb:** sharpen Discord executive briefing standard and ADHD accommodations ([6187d9d](https://github.com/nicsuzor/academicOps/commit/6187d9d55dde7c4485ff83f2a3020e427b61dd36))
- **pkb:** sharpen Discord executive briefing standard and ADHD accommodations ([034ecd2](https://github.com/nicsuzor/academicOps/commit/034ecd26c3f6d8410a13b4b46a645b9f8b2e29f2))
- **polecat:** add dynamic host port mapping (-P/--port) for container port 8080 ([5855111](https://github.com/nicsuzor/academicOps/commit/5855111823715ac12ddec80d0e67b8ba1e5f7565))
- **polecat:** container seed construction and detached launch ([86a3e8f](https://github.com/nicsuzor/academicOps/commit/86a3e8f9744b4cbd3d69868f30be7c3c34b5d752))
- **polecat:** container seed construction and detached launch ([a808bcc](https://github.com/nicsuzor/academicOps/commit/a808bcc439482171ba1ea8fdd739b641039dc792))
- **polecat:** define project aliases in polecat.yaml and auto-canonicalize across polecat and OTEL ([e459a35](https://github.com/nicsuzor/academicOps/commit/e459a351fd7ba77767b8d832f971ffe8dfa9261b))
- **polecat:** disable agy's feedback survey prompt ([#2624](https://github.com/nicsuzor/academicOps/issues/2624)) ([b8e1311](https://github.com/nicsuzor/academicOps/commit/b8e131157c0055acfafae92cffb26faa49e32647))
- **polecat:** expose container port 8080 and publish dynamic host port by default ([a7130fc](https://github.com/nicsuzor/academicOps/commit/a7130fc45d30818ca86b5ce26c4daf818f513f79))
- **polecat:** forward GENAI_ENGINE_TRACE_ENDPOINT and protocol from env, set task identifier ([f9e3941](https://github.com/nicsuzor/academicOps/commit/f9e39418b7f7ced64fd2a39fafba92421d7d4f0b))
- **polecat:** implement remote freshness base-ref resolution ([480b4c7](https://github.com/nicsuzor/academicOps/commit/480b4c73d8873663b335fa82dfc8ddf1cd3d5c2c))
- **polecat:** polecat base-ref resolution and remote freshness ([e6a44a6](https://github.com/nicsuzor/academicOps/commit/e6a44a645f9850a469c2454ea48dc84c066ec526))
- **polecat:** provide option to mount shared scratch space at /scratch ([56dc12c](https://github.com/nicsuzor/academicOps/commit/56dc12c3b792104917bf088135b8591e4117a523))
- **polecat:** read configs in a DRY way from polecat.yaml with no env var fallback ([b78be37](https://github.com/nicsuzor/academicOps/commit/b78be3785a8576f9000495881775c255357037d1))
- **polecat:** resolve source branch from --branch, fallback to origin refs, and speed up clones with --no-checkout ([c45c28f](https://github.com/nicsuzor/academicOps/commit/c45c28f528d4bbcd46a0b0bb2d6551fa97a91042))
- **polecat:** set CLAUDE_CODE_ENABLE_TODO_TOOLS=1 in containers ([2ec494d](https://github.com/nicsuzor/academicOps/commit/2ec494da4187e1465aea5cfc8394d5d3abb05bb9))
- **polecat:** set CLAUDE_CODE_ENABLE_TODO_TOOLS=1 in containers ([30f7219](https://github.com/nicsuzor/academicOps/commit/30f7219da8b0ded87baf51bf2174a8caac113cd8))
- **polecat:** surface and warn on container image staleness ([e14a148](https://github.com/nicsuzor/academicOps/commit/e14a14837016edcd549aee9bdaf3c1ce933535c4))
- **pre-commit:** reinstall H39 horizontal rule prohibition and R5.6 orphan md gate ([a2b5d20](https://github.com/nicsuzor/academicOps/commit/a2b5d20efd10eeb3743369dcb80d72cba6bbd13a))
- **reconcile:** wire sent-mail ground-truth into the existing aged-task check ([8e55155](https://github.com/nicsuzor/academicOps/commit/8e55155ae0cccf49a23806acb4690a23e86bf5de))
- **reconcile:** wire sent-mail ground-truth into the existing aged-task check ([953f848](https://github.com/nicsuzor/academicOps/commit/953f8483a0223e958a0f9a7b9e86919471dc2cc5))
- rename priority to intent, establish scoring authority, and author pauli prioritisation doctrine ([#2555](https://github.com/nicsuzor/academicOps/issues/2555)) ([d0b3ab0](https://github.com/nicsuzor/academicOps/commit/d0b3ab0e1d849bb82d062ea2f26ab4ae1dbf0456))
- **rules:** add No Shitty NLP and Agentic-First Design project rule ([31daca2](https://github.com/nicsuzor/academicOps/commit/31daca21cd0160b9e9177686c781ff19c5444141))
- **rules:** add No Shitty NLP and Agentic-First Design project rule ([9f0e350](https://github.com/nicsuzor/academicOps/commit/9f0e350c6d6c9039fda355651016ca04728df578))
- **rules:** enforce no filesystem fallback and PKB target weight SSOT ([#2560](https://github.com/nicsuzor/academicOps/issues/2560)) ([f308383](https://github.com/nicsuzor/academicOps/commit/f308383287dba4536481251e951840054379d2e1))
- **scripts:** add 4-pane tmux launcher script for persistent named agents ([f9bdf4e](https://github.com/nicsuzor/academicOps/commit/f9bdf4e0d501977a1af297da67b66d68cde57983))
- **scripts:** add 4-pane tmux launcher script for persistent named agents ([e7d94d5](https://github.com/nicsuzor/academicOps/commit/e7d94d588fca388516ccf0ce21fbd4fa7a0a62f0))
- show otel tracing config in SessionStart hook ([15cabe5](https://github.com/nicsuzor/academicOps/commit/15cabe5d5f865044e8ce94afde80cf26f7cfa682))
- show plugin/pkb versions and injected files in SessionStart hook ([645f541](https://github.com/nicsuzor/academicOps/commit/645f541bd0eff9b3a2c2b2ee960acf23534f15f7))
- **spec:** establish task/filename naming standards, graph-relationship decisions, and canonical task body template ([c6c3ece](https://github.com/nicsuzor/academicOps/commit/c6c3ece8264810340b6874c07e84170ef145c5b2))
- **specs:** add short-form linked rule references to enforcement map column 1 ([69be526](https://github.com/nicsuzor/academicOps/commit/69be5264db843c19041d148f0d3762fd246e2771))
- **specs:** consolidate enforcement map with severity index and repo-local template ([8604815](https://github.com/nicsuzor/academicOps/commit/86048151447288e531ece0a52cd40ed4fc420ed0))
- **specs:** decouple underlying substantive norms from persona prompt carriers in enforcement map ([92ea759](https://github.com/nicsuzor/academicOps/commit/92ea7596439f784623b4de43dd536ed65740ad32))
- **telemetry:** leverage Phoenix MCP in debug skill and enforce trace endpoint in entrypoint ([b1119a3](https://github.com/nicsuzor/academicOps/commit/b1119a39841a7985ef9f8c65807185e2540e07ff))
- **templates:** add wf-decompose-knob, the subject half of the knob trial ([8caec12](https://github.com/nicsuzor/academicOps/commit/8caec12158eb49829f1ca6b19d1b00f219da000a))
- **templates:** add wf-decompose-trial, replacing the over-engineered knob ([781a5a6](https://github.com/nicsuzor/academicOps/commit/781a5a63a6649ade0263b1bccdca3294461ee2b1))
- **templates:** add wf-trial-critique generic blind-run fragment ([8aa63db](https://github.com/nicsuzor/academicOps/commit/8aa63dbbf460421de23f6c5dec6e16ce6e151a87))
- **tracing:** parent subagent traces hierarchically ([e48c2a4](https://github.com/nicsuzor/academicOps/commit/e48c2a410dd8a99cf0ea471ba17c26a861bea678))
- **transcripts:** replace legacy transcript pipeline with Phoenix OTel trace renderer ([4f9db74](https://github.com/nicsuzor/academicOps/commit/4f9db749d6f90b7f7c13d531fc97977e5ab150cb))
- **transcripts:** replace legacy transcript pipeline with Phoenix OTel trace renderer ([987f863](https://github.com/nicsuzor/academicOps/commit/987f863dee643742ed815a6ce975020258e7609c))
- **v0.9.1:** remove dist repo/branch distribution; distribute directly from repository ([233569e](https://github.com/nicsuzor/academicOps/commit/233569e6e88d5a9300925b62e5f6882d72ebc96c))
- **workflows:** archive composed workflow templates across tiers for v0.9 reset ([9abde0c](https://github.com/nicsuzor/academicOps/commit/9abde0ce53de6a35388458f573546a7015438a24))
- **workflows:** archive composed workflow templates across tiers for v0.9 reset ([fcfa5f7](https://github.com/nicsuzor/academicOps/commit/fcfa5f71a082f0ce40c06bb98d7ac1acd1d90bf6))

### Bug Fixes

- address review comments on PR [#2469](https://github.com/nicsuzor/academicOps/issues/2469) and resolve broken doc reference ([c4d4cec](https://github.com/nicsuzor/academicOps/commit/c4d4cec333cfa495faf03f507157bad93b3c61de))
- **agents,specs:** standardize agent frontmatter, reconcile authority spec, and cleanup docs ([5682508](https://github.com/nicsuzor/academicOps/commit/5682508d768ff45c7e87709ef6ba9c7edac799f7))
- **agents,specs:** standardize agent frontmatter, reconcile authority spec, and cleanup docs ([4951ada](https://github.com/nicsuzor/academicOps/commit/4951ada68dd8c6f815c02f8e352bf5c105f991a9))
- **agents:** add held-turn contract and absorb-only gap-flags to ida, forbid sleep barriers in james (closes [#2475](https://github.com/nicsuzor/academicOps/issues/2475), [#2476](https://github.com/nicsuzor/academicOps/issues/2476), [#2435](https://github.com/nicsuzor/academicOps/issues/2435)) ([#2550](https://github.com/nicsuzor/academicOps/issues/2550)) ([0c1180c](https://github.com/nicsuzor/academicOps/commit/0c1180c451e7f0d4e0668267705886c54f6cd6f4))
- **agents:** restore allowedTools, disallowedTools, and permissionMode in agent frontmatter ([88e8069](https://github.com/nicsuzor/academicOps/commit/88e80696381b03f35c394ce0eb53c4cf6e22b71d))
- **brief:** remove instructions to emit speculative review and sign-off nodes ([758413d](https://github.com/nicsuzor/academicOps/commit/758413dedfb4e64d9db31ad77e619d7ea57175a5))
- **brief:** run /q first if prompt arrives without task id ([1c7b9a4](https://github.com/nicsuzor/academicOps/commit/1c7b9a4df2199ed645295c9325ef6476744d8e6e))
- **build/agy:** omit tools frontmatter when no tools are specified ([403c97a](https://github.com/nicsuzor/academicOps/commit/403c97a9911b485a0065ad1683b91f64df0a7b29))
- **build/agy:** restore explicit tools vocabulary emission for agy agents ([c9b2d10](https://github.com/nicsuzor/academicOps/commit/c9b2d10d83dc3f394139e1e0d5d58d8e5054e755))
- **build/agy:** restrict agy accepted tools to registered set in container ([76c0af7](https://github.com/nicsuzor/academicOps/commit/76c0af74b8af8a5b8e5d79038fb74aee2991a7f9))
- **build:** add ListAgents to the tool_map vocabulary ([42bdb80](https://github.com/nicsuzor/academicOps/commit/42bdb80c9bc72bb7f670ed8f1ce3d9cce81c8ec2))
- **build:** add ListAgents to the tool_map vocabulary ([2e67764](https://github.com/nicsuzor/academicOps/commit/2e67764bc723b4add2a4d98f6e867483b009266d))
- **build:** omit mcpServers string list in agy agent frontmatter ([9edb529](https://github.com/nicsuzor/academicOps/commit/9edb52973f802a46dc38ec090054199c3b92e046))
- **build:** omit mcpServers string list in agy agent frontmatter ([f7f5335](https://github.com/nicsuzor/academicOps/commit/f7f53355d72ba2818caec4a23369e9eb7ea2734b))
- **build:** resolve orchestrate-to-aops migration fallout and client mcp splitting ([db35e96](https://github.com/nicsuzor/academicOps/commit/db35e96daa30a803c169d0c895fab26af1dc3805))
- **build:** stop baking PKB_MCP_URL into places that already resolve it live ([4fb84ec](https://github.com/nicsuzor/academicOps/commit/4fb84ecfae287b76f55a43e28416dbb35e7c53e0))
- **build:** stop patch-dev-mcp freezing PKB_MCP_URL into every dist ([f0b4c60](https://github.com/nicsuzor/academicOps/commit/f0b4c60055a32fbf911fdd981ff7000ca126d51f))
- **framework-gate:** rename bare human-approval to wf-human-approval ([3ffebf8](https://github.com/nicsuzor/academicOps/commit/3ffebf87b0c18c4905665a4e23fa702cd488db05))
- **framework-gate:** rename bare human-approval to wf-human-approval ([79ad733](https://github.com/nicsuzor/academicOps/commit/79ad733e816d1c94abb307a85ad33fa8c0738f38))
- **hearsay:** add status/provenance-first logic-check to hearsay.md and james.md:50 ([ae0b0af](https://github.com/nicsuzor/academicOps/commit/ae0b0af28e9aaa728a7ef7b4083b12f46a7ea499))
- **hearsay:** status/provenance-first logic-check ([#2570](https://github.com/nicsuzor/academicOps/issues/2570)) ([5c2326e](https://github.com/nicsuzor/academicOps/commit/5c2326ea47ada4dbf4cc7fd37519663c1da39a13))
- **hooks:** address review comments and make test suite green ([7d16446](https://github.com/nicsuzor/academicOps/commit/7d16446a4fc403d307a71622afa74536b2153e76))
- **hooks:** resolve pkb binary from PATH or hook cwd without hardcoded paths ([57be841](https://github.com/nicsuzor/academicOps/commit/57be841a90476a1e46a56e7c5540c1b93b79ce63))
- **ida:** give §2 an arrival-time contract -- state + action, not prohibition ([a8a0bcb](https://github.com/nicsuzor/academicOps/commit/a8a0bcb8262d600cd436fd054f8a695db629bc19))
- **ida:** give §2 an arrival-time contract -- state + action, not prohibition ([4ae7f3c](https://github.com/nicsuzor/academicOps/commit/4ae7f3c139c87262d6da3a3ecd3edf1927b90e60))
- **ida:** ssh -t must precede the destination in pc's attach command ([fde691d](https://github.com/nicsuzor/academicOps/commit/fde691d122dafe0820fce9cb1a59fa9f383baa64))
- **isp-orphans-bundle-s1:** retire pr-reviewer.agent.md, restore probes.md evidence, wire assumption_checks.py ([04379fa](https://github.com/nicsuzor/academicOps/commit/04379fa25a85bc4fb8cace9398fd59bfb4f8159d))
- **isp-orphans:** retire pr-reviewer.agent.md, restore probes.md evidence, wire assumption_checks.py ([5e2f9a0](https://github.com/nicsuzor/academicOps/commit/5e2f9a0aa41c93b2320c17cc47e42452625cffdc))
- **learn:** sharpen root-cause validity rules and remedy fit ([bac06a7](https://github.com/nicsuzor/academicOps/commit/bac06a7eb0fa28dd68002d0e853f9808dbf986cc))
- **learn:** sharpen root-cause validity rules and remedy fit ([884a96e](https://github.com/nicsuzor/academicOps/commit/884a96ed611b454dbe420c17b5f7411b2585fa5d))
- **lint:** make dprint the only markdown formatter, autofix house rules ([4b88f48](https://github.com/nicsuzor/academicOps/commit/4b88f4832ed000ebab7d7e900bb65ff68211bd27))
- **lint:** move the em-dash ban out of markdownlint into its own hook ([06d5bef](https://github.com/nicsuzor/academicOps/commit/06d5bef537ba84781a8a867ad2e0662ef736da3e))
- **orchestrate:** delete dead otel_tracer_core.py ([43ab64b](https://github.com/nicsuzor/academicOps/commit/43ab64b078ad73011f290c10519d2e07fc705982))
- **orchestrate:** fail-fast session.id, share root id with subagents, drop dead trace-inheritance machinery ([cde7211](https://github.com/nicsuzor/academicOps/commit/cde7211d2ffad8d3892bda573e61e46d42ec2837))
- **orchestrate:** guard agy_stop to the genuine end-of-turn payload ([9e5684c](https://github.com/nicsuzor/academicOps/commit/9e5684c49b1beefbf4dba0b2ca4abadfe7176a48))
- **orchestrate:** make OTel tracer hooks harness-agnostic, fix agy_tracer.discover_config ([c7f564a](https://github.com/nicsuzor/academicOps/commit/c7f564a64add8ff59b1133302eb14d67b2f9424c))
- **orchestrate:** remap agy PostInvocation to no-op, fix agy span parentage/kinds ([88564db](https://github.com/nicsuzor/academicOps/commit/88564dbcd9ce7cf6db1bb7e6bf74bfd234b14678))
- **otel:** add parent_span_id extraction to agy_tracer and fallback to transcriptPath ([eb66295](https://github.com/nicsuzor/academicOps/commit/eb66295e9885956db2d307b36acc73f2fd800606))
- **otel:** unify Phoenix project naming to academicOps, decouple task IDs, and purge legacy arthur attributes ([50ecb01](https://github.com/nicsuzor/academicOps/commit/50ecb01b47fe62b4db396671de5e0696856ef1ba))
- **otel:** unify Phoenix project naming to academicOps, decouple task IDs, and purge legacy arthur attributes ([fa8e4b6](https://github.com/nicsuzor/academicOps/commit/fa8e4b624325979d0a271e043a7266efb585235b))
- **pauli:** no meta-commentary or task links in bodies; route body writing through craft ([9ee8db5](https://github.com/nicsuzor/academicOps/commit/9ee8db5c962e49961ddd840beaa2bd44e39c0f34))
- **pauli:** task bodies enumerate outcomes and instruct rather than argue ([7efe017](https://github.com/nicsuzor/academicOps/commit/7efe017cfc9d7699dd2709eabf7b771d067398c8))
- **pc:** add pc to bashScopes to match allowedTools Bash(pc *) ([cf93b77](https://github.com/nicsuzor/academicOps/commit/cf93b772cd2afd5b60b4c7fcc5a3c887ebeda518))
- **pkb:** enforce two-step status mutation contract and forbid batch_update for demotions ([4caa9dc](https://github.com/nicsuzor/academicOps/commit/4caa9dc765a68a164fbfe0d77272c13d705c455d))
- **pkb:** enforce two-step status mutation contract and forbid batch_update for demotions ([87d44cc](https://github.com/nicsuzor/academicOps/commit/87d44cc049bfe414b283b7b9c8c628a6a3190a6c))
- **pkb:** let hydrate and dump reach PKB via the pkb CLI, not just MCP ([42e492d](https://github.com/nicsuzor/academicOps/commit/42e492dd046ed8b35a38294f8c51e2fe894a714f))
- **pkb:** reconcile must record merged PRs as settled and never re-open human decisions ([1bc49a9](https://github.com/nicsuzor/academicOps/commit/1bc49a9a3ce9ce0e6286627bbfc8cda2a5446ec9))
- **pkb:** reconcile must record merged PRs as settled and never re-open human decisions ([5ba0c8d](https://github.com/nicsuzor/academicOps/commit/5ba0c8d7316d7db62a2269f9d7d809ea601e7ce3))
- **pkb:** remove direct status (blocked) write paths and enforce derived blocks edges ([a443356](https://github.com/nicsuzor/academicOps/commit/a443356c089decd9477852b7ba9851f683ea1c90))
- **pkb:** remove direct status (blocked) write paths and enforce derived blocks edges ([43aff84](https://github.com/nicsuzor/academicOps/commit/43aff84a6011348aa250fa02a7ddecf4d3d89f86))
- **pkb:** remove pkb_context references from q and brief skills ([ebbb9fc](https://github.com/nicsuzor/academicOps/commit/ebbb9fc51e82e773d1d3546eccf22e7def73b802))
- **pkb:** remove pkb_context references from q and brief skills ([e443f64](https://github.com/nicsuzor/academicOps/commit/e443f642e9d10f54f699dac4b8263824bf24823f))
- **polecat/permissions:** grant unrestricted permissions and fix session_start handler ([6e4ef8a](https://github.com/nicsuzor/academicOps/commit/6e4ef8aa247a05c7151380a7e7621be045b3aed4))
- **polecat:** anchor staleness check to canonical HEAD, not clone base_sha ([8b58052](https://github.com/nicsuzor/academicOps/commit/8b580528dbb7e39b2f4b228b203948378e1452df))
- **polecat:** default to not including --agent flag ([6e44e39](https://github.com/nicsuzor/academicOps/commit/6e44e3942112ff3ea08ed7814cc8459e02bc3f5e))
- **polecat:** implement rule 3 and fail-closed base-ref resolution ([3891f41](https://github.com/nicsuzor/academicOps/commit/3891f41a1e00e055ec7ad0b37a803a67d19dedda))
- **polecat:** keep credential values off the docker command line ([cce3c16](https://github.com/nicsuzor/academicOps/commit/cce3c1613f4ba165f7d0291c17477c545f34868e))
- **polecat:** keep credential values off the docker command line ([84d1b76](https://github.com/nicsuzor/academicOps/commit/84d1b76da862a1bf909630715b227443652d83ea))
- **polecat:** seed /aops:pull, not /pkb:pull, in container launch ([6dd392e](https://github.com/nicsuzor/academicOps/commit/6dd392e35cb430d6149c160d3d85216b38a8b375))
- **polecat:** seed /aops:pull, not /pkb:pull, in container launch ([edc8598](https://github.com/nicsuzor/academicOps/commit/edc859826456d2a767ba540c1c8b499326340688))
- **polecat:** STALE_LOCAL_BUILD fires on missed release, not any commit diff ([6c6ad92](https://github.com/nicsuzor/academicOps/commit/6c6ad92159505c26747a47f65f70385e5b66f23f))
- **polecat:** STALE_LOCAL_BUILD fires on missed release, not any commit diff ([d346d3e](https://github.com/nicsuzor/academicOps/commit/d346d3e1dbe0e510d58d765c5767c74419465db5))
- **polecat:** staleness check disagrees with docker-build about 'current' ([3d5e3a6](https://github.com/nicsuzor/academicOps/commit/3d5e3a6f4f14b333fa87285ee3335c62059a5c72))
- **polecat:** stop the new tests leaking real credentials, require run_env ([caaf8f9](https://github.com/nicsuzor/academicOps/commit/caaf8f948792c0bc7aee21359d686874314c1f71))
- **polecat:** target worktree base HEAD for push/PRs and forward base branch env ([96a8673](https://github.com/nicsuzor/academicOps/commit/96a8673910558a9516c1ab0a0586a1e0f714a2fc))
- **polecat:** widen mapping annotation in _resolve_section_env to Mapping ([8787ab3](https://github.com/nicsuzor/academicOps/commit/8787ab31c511cdf722dcd790551f00eb88f3f2ba))
- **polecat:** widen mapping annotation in _resolve_section_env to Mapping ([538c5c6](https://github.com/nicsuzor/academicOps/commit/538c5c63dd37df463c6b0f6958b8f2f3202f8a79))
- prohibit direct runtime plugin edits and add strategic-review spec (closes [#2390](https://github.com/nicsuzor/academicOps/issues/2390), [#2424](https://github.com/nicsuzor/academicOps/issues/2424)) ([18dab11](https://github.com/nicsuzor/academicOps/commit/18dab1109144121d6dd8e9a6472cb920bd3ad112))
- prohibit direct runtime plugin edits and add strategic-review spec (closes [#2390](https://github.com/nicsuzor/academicOps/issues/2390), [#2424](https://github.com/nicsuzor/academicOps/issues/2424)) ([7c23503](https://github.com/nicsuzor/academicOps/commit/7c2350332466519c6d02d9b50d7b3a901167fecb))
- **q:** correct stated_weight scale, queue user-invoked captures, add consolidation rule ([#2622](https://github.com/nicsuzor/academicOps/issues/2622)) ([273e826](https://github.com/nicsuzor/academicOps/commit/273e826263f2ce17766bb458380465650b6930b2))
- **refs:** correct plugins/pkb references to plugins/aops-core and set PKB_MCP_URL in test_detached_mode ([ce13f51](https://github.com/nicsuzor/academicOps/commit/ce13f5163104fec74026c2066118110713c6e510))
- **refs:** make `make lint` green on v0.9.1 ([#2558](https://github.com/nicsuzor/academicOps/issues/2558)) ([d1657d7](https://github.com/nicsuzor/academicOps/commit/d1657d7bbc59498ad73eefc652958c678aa681dc))
- **refs:** repoint stale plugins/rbg/pyproject.toml references ([f973352](https://github.com/nicsuzor/academicOps/commit/f9733529f0cd3c28ea224fc3bde155f8ad989c2a))
- **refs:** update plugins/aops-core paths to plugins/aops in ida-supervision-migration.md ([d8555a9](https://github.com/nicsuzor/academicOps/commit/d8555a99206a37d397a6b24320a84b64bbf03926))
- repair test-suite fallout from PR [#2498](https://github.com/nicsuzor/academicOps/issues/2498)'s ida-into-pkb merge ([d51eaad](https://github.com/nicsuzor/academicOps/commit/d51eaadb6891a4b713577772f5061ad705f120d7))
- repair test-suite fallout from PR [#2498](https://github.com/nicsuzor/academicOps/issues/2498)'s ida-into-pkb merge ([9460558](https://github.com/nicsuzor/academicOps/commit/94605582dd0c2b241fc6b20598fa9bb0872b8c02))
- **scripts:** launch named agents from WSL host with docker exec for containerized roles ([bfa0633](https://github.com/nicsuzor/academicOps/commit/bfa0633000fb4e545c64eea3c2656e3283e2ca0e))
- **security:** reinstate Layer 2 commit-time secret backstop ([e085c36](https://github.com/nicsuzor/academicOps/commit/e085c3671112947a2affd0fe8f21d3680b97c8df))
- **security:** reinstate Layer 2 commit-time secret backstop ([bcb1744](https://github.com/nicsuzor/academicOps/commit/bcb174468cc23788838f421b9136425e4731c185))
- **skills:** harden brief and q skills against nine verified defects and adopt ideal brief spec ([1659c27](https://github.com/nicsuzor/academicOps/commit/1659c2754f2399473784f4413ce99f5d563a306f))
- **skills:** remove non-canonical task status mandates ([cff3388](https://github.com/nicsuzor/academicOps/commit/cff33881a0c62008ab23dd1a9779d19a52523148))
- **skills:** remove non-canonical task status mandates ([1a39e5b](https://github.com/nicsuzor/academicOps/commit/1a39e5b2c6f03b5507ee8c16b270d24ed76b0093))
- **skills:** use on-PATH polecat executable in polecat launcher skill ([d590475](https://github.com/nicsuzor/academicOps/commit/d590475e6757f7fabd3e1df2a540504d5ba48449))
- **skills:** use on-PATH polecat executable in polecat launcher skill ([6ada336](https://github.com/nicsuzor/academicOps/commit/6ada33622c318564f92f450a79b47af557538411))
- spare HTML numeric metrics from redaction; update agent-authority spec (closes [#2406](https://github.com/nicsuzor/academicOps/issues/2406), [#2397](https://github.com/nicsuzor/academicOps/issues/2397), [#2407](https://github.com/nicsuzor/academicOps/issues/2407)) ([#2546](https://github.com/nicsuzor/academicOps/issues/2546)) ([bc58389](https://github.com/nicsuzor/academicOps/commit/bc583894c7d0f2e11845a9b06da35ba81be36a72))
- **specs:** correct drifted line citations and unbacked rows in ENFORCEMENT-MAP.md ([1d90c2e](https://github.com/nicsuzor/academicOps/commit/1d90c2e2798724475d67aa486fb3f5730092707e))
- **specs:** correct drifted line citations and unbacked rows in ENFORCEMENT-MAP.md ([ddea2c7](https://github.com/nicsuzor/academicOps/commit/ddea2c717a8b123e923e93591a29ad1d0c0ceb61))
- **specs:** update prompt-hydration spec status from implemented to proposed (closes [#2439](https://github.com/nicsuzor/academicOps/issues/2439)) ([1125cd4](https://github.com/nicsuzor/academicOps/commit/1125cd43eed8a3a3be2635dd661cc09160083087))
- **specs:** update prompt-hydration spec status from implemented to proposed (closes [#2439](https://github.com/nicsuzor/academicOps/issues/2439)) ([6af2a74](https://github.com/nicsuzor/academicOps/commit/6af2a74315561176911b2cdcba5156815040da7a))
- **specs:** update supervision-split spec with shipped supervised-development doctrine (closes [#2415](https://github.com/nicsuzor/academicOps/issues/2415)) ([1db8690](https://github.com/nicsuzor/academicOps/commit/1db8690104ce651a8dc42eccf981820d19b28422))
- **specs:** update supervision-split spec with shipped supervised-development doctrine (closes [#2415](https://github.com/nicsuzor/academicOps/issues/2415)) ([92a2a5f](https://github.com/nicsuzor/academicOps/commit/92a2a5fa0bf813f47a9d8fe14e970bc7def475c3))
- **templates:** daemon contradiction, Excalidraw dedupe, frontmatter, false parser claim ([1222eb7](https://github.com/nicsuzor/academicOps/commit/1222eb718e3b03994991cbda8ce3b69ce2fcda0c))
- **templates:** resolve daemon contradiction, dedupe Excalidraw mechanics, close frontmatter, fix false parser claim ([e570a79](https://github.com/nicsuzor/academicOps/commit/e570a797fe39af8f097eb639e7e4549113be8330))
- **templates:** resolve wf-brief-composition-verify contradiction and dead refs ([bc08cd8](https://github.com/nicsuzor/academicOps/commit/bc08cd8ff605c48029945ecf7c1b06c9df1a5f1b))
- **templates:** resolve wf-brief-composition-verify contradiction and dead refs ([0fc1676](https://github.com/nicsuzor/academicOps/commit/0fc1676cc96ac541e6ee7d206f110bcf4d7491de))
- **tests:** set PKB_MCP_URL in test_image_staleness base mocks ([b4345b7](https://github.com/nicsuzor/academicOps/commit/b4345b7174b0abc7581ca6eaa426ccb87227c663))
- **tick:** stop instructing assignment of decision nodes to the user ([#2623](https://github.com/nicsuzor/academicOps/issues/2623)) ([ecfd4f0](https://github.com/nicsuzor/academicOps/commit/ecfd4f0344f9e19d2ec76d5d490260c03caf09f5))
- **tracing:** forward all GENAI_ENGINE env vars on polecat and launchd ([e862e73](https://github.com/nicsuzor/academicOps/commit/e862e733b07b6c21559880cffd8566b02fe314fd))
- **transcripts:** address PR [#2470](https://github.com/nicsuzor/academicOps/issues/2470) review comments on trace markdown and CLI modes ([a8083df](https://github.com/nicsuzor/academicOps/commit/a8083df757bfd88ce446866451672215727d228d))
- **transcripts:** redact quoted secrets with spaces, escaped quotes, and fullwidth colons (closes [#2405](https://github.com/nicsuzor/academicOps/issues/2405)) ([#2547](https://github.com/nicsuzor/academicOps/issues/2547)) ([df585d6](https://github.com/nicsuzor/academicOps/commit/df585d6d9dbb2a7388e5c7f72aafc06e5141a410))
- untrack otel.txt, patch.diff, tests/test_cope.py.orig ([ff911a6](https://github.com/nicsuzor/academicOps/commit/ff911a69066c11183e092f5a20e9ba676b710316))
- update broken references post-skill-reorganization and allow historical spec paths ([1f959a5](https://github.com/nicsuzor/academicOps/commit/1f959a5b0652982ca90942fd0242097c38ade7a6))
- update broken references post-skill-reorganization and allow historical spec paths ([ec0c186](https://github.com/nicsuzor/academicOps/commit/ec0c186189b3cc886bb90a2fd37654665ebf0efc))
- **workflows:** restore 10 workflow templates to universal tier and resolve duplicate pairs ([4937d42](https://github.com/nicsuzor/academicOps/commit/4937d4278690339abe9cca0e0aa9cc6a5e9b52c7))

### Code Refactoring

- **craft:** ship craft as a generic plugin skill ([ac2e4dd](https://github.com/nicsuzor/academicOps/commit/ac2e4dde3acf8adbb5983894f85aed2b178f2495))
- **debug:** dedupe Phoenix span-store facts into lib/, split debug SKILL.md ([ba47aae](https://github.com/nicsuzor/academicOps/commit/ba47aae3caf3bf551293aa8655a73bed2f918ae0))
- **debug:** dedupe Phoenix span-store facts, split debug SKILL.md ([08d2644](https://github.com/nicsuzor/academicOps/commit/08d26446dd8cea2a9fcd483fa7a5e8ce77869ed6))
- **dist:** remove dist branch distribution; distribute directly from repository ([16cdf26](https://github.com/nicsuzor/academicOps/commit/16cdf26e5d9a7537a86b5aa201dbddd5b433e95e))
- **learn:** revoke the /learn skill's remedy authority ([f737376](https://github.com/nicsuzor/academicOps/commit/f737376dbdc1f1482c02af665c0a7aa190a4dd62))
- **learn:** revoke the skill's remedy authority ([18f958c](https://github.com/nicsuzor/academicOps/commit/18f958c5b39e2046daba599f4fb1e66c806601d5))
- **packaging:** rename pkb plugin back to aops-core ([8a8b4a7](https://github.com/nicsuzor/academicOps/commit/8a8b4a794bcc49d70c44b1aebac005889dca80d5))
- **pkb:** rewrite brief skill to ideal-task-brief spec ([8371ad9](https://github.com/nicsuzor/academicOps/commit/8371ad9734ddb2e7e79fba0c8f2ca2bd32af8c5f))
- **plugins:** merge orchestrate plugin into aops ([2de5739](https://github.com/nicsuzor/academicOps/commit/2de5739796a5099a98baf63f4752a33562fcb7df))
- **skills:** update reconcile and consolidation to call /q for repositioning and deduplicate instructions ([5efa385](https://github.com/nicsuzor/academicOps/commit/5efa3859786bcc94cb7a2a1c7eab2ab80ba6c102))
- **skills:** update reconcile and consolidation to call /q for repositioning and deduplicate instructions by reference ([d372767](https://github.com/nicsuzor/academicOps/commit/d3727674348bda225118ba410a158515f255e7d2))
- **workflows:** restructure the universal template library ([512c430](https://github.com/nicsuzor/academicOps/commit/512c4306370d3677787f1268222fd5f47aafb96e))

### Documentation

- **core:** remove container field-test requirement from CORE.md ([24f6e6a](https://github.com/nicsuzor/academicOps/commit/24f6e6ac3ac303f613893605f9e7a928c3d71ca6))
- **core:** require a live-client field test, owned by marsha, for every plugin change ([1e6af5c](https://github.com/nicsuzor/academicOps/commit/1e6af5c8f14db31e966fa993d3628be429424ba9))
- cull agent-authority, dead references, and prose-pinning tests ([16981ef](https://github.com/nicsuzor/academicOps/commit/16981ef1c204436ac6d1fc0394bc1b73b053c93e))
- **debug skill:** add subagent lifecycle correlation recipes to Phoenix forensics ([035dcb7](https://github.com/nicsuzor/academicOps/commit/035dcb79781e28ec951b4bed6c26d3e0eca2ed7d))
- **debug:** record agy tool-vocabulary contract, fix MCP scoring, add live-fix-loop ([bb905fb](https://github.com/nicsuzor/academicOps/commit/bb905fb8aa7318b46ae68627aec2bfc240be287d))
- delete instruction-authoring guidance craft now owns ([460f71a](https://github.com/nicsuzor/academicOps/commit/460f71a5270338719792df3f218eb51fe04a4367))
- **enforcement-map:** correct stale polecat invocation citation ([b94e4b2](https://github.com/nicsuzor/academicOps/commit/b94e4b2ef39d78fea756f743abfe7ac2de8cda1d))
- **enforcement:** reorder bands and promote canonical escalation ladder ([8c5b972](https://github.com/nicsuzor/academicOps/commit/8c5b9721c809664f0a2a2c1b4282ff001b2e6177))
- **enforcement:** reorder bands and promote canonical escalation ladder ([6a5f2d0](https://github.com/nicsuzor/academicOps/commit/6a5f2d0d688731487773e46d6b9cc60a86887c8c))
- fix install/config claim and hook wiring drift in ARCHITECTURE.md ([8782095](https://github.com/nicsuzor/academicOps/commit/878209599a2af4716a7779ad9731be5587fba580))
- fix install/config claim and hook wiring drift in ARCHITECTURE.md ([f9be314](https://github.com/nicsuzor/academicOps/commit/f9be314123ae8925f879e0b89355dec39626db3e))
- **ida,sara:** establish dispatch boundary between Ida and Sara ([1786df5](https://github.com/nicsuzor/academicOps/commit/1786df55464bdccea630a6aafbde086bd9dcafb6))
- **ida,sara:** establish dispatch boundary between Ida and Sara ([fb2fe11](https://github.com/nicsuzor/academicOps/commit/fb2fe11b6cf8aef99027e82c49a757cb2624d61c))
- **ida:** add subagent return channel rule to dispatch workflow ([a25692b](https://github.com/nicsuzor/academicOps/commit/a25692bcb6e63d955db0ef2b52768dc7ae5ac037))
- **ida:** add subagent return channel rule to dispatch workflow ([bccd1cd](https://github.com/nicsuzor/academicOps/commit/bccd1cdbaf5eeaa5fbf3bdfb46d7ced62a5ac241))
- **james:** make agent naming an obligation, not advice ([65ddb54](https://github.com/nicsuzor/academicOps/commit/65ddb542fcaae02711bc252408c2b8a52414ab21))
- **james:** make agent naming an obligation, not advice ([d2c44af](https://github.com/nicsuzor/academicOps/commit/d2c44af9cf1c4c409350e534e52382a836ecd870))
- **pkb:** mark daily-skill spec as superseded by the PKB daily-note template ([23278b0](https://github.com/nicsuzor/academicOps/commit/23278b02650dc76c8adf291ec1cdbe9115d5b26e))
- **polecat:** add engineering design spec for base-ref resolution ([db8a832](https://github.com/nicsuzor/academicOps/commit/db8a832865a4030bc9fef2f3159db7b54f0103e2))
- radically simplify 27 instruction and spec files under the craft standard ([da70baa](https://github.com/nicsuzor/academicOps/commit/da70baae332d7c2cdd62f83e67710c781d39dea5))
- repoint dangling refs and reconcile stale claims in shipped surfaces ([b7acc3e](https://github.com/nicsuzor/academicOps/commit/b7acc3ee17a8d591e844de7e5129ab8f54f1f837))
- repoint dangling refs and reconcile stale claims in shipped surfaces ([11db986](https://github.com/nicsuzor/academicOps/commit/11db986919958e89f5337bb89451c5a92c324dd8))
- second craft wave -- cut 11.4k lines across skills, agents, and specs ([b4c5174](https://github.com/nicsuzor/academicOps/commit/b4c5174a02efbc5c5ed9722b48d9bb61408342ce))
- **session-trace:** update skill instructions to search sessions by short slug ([6731095](https://github.com/nicsuzor/academicOps/commit/6731095e182aa384b48cf61822ece8ca22b27565))
- **specs:** document allowedTools/hooks/memory/initialPrompt as valid agent frontmatter ([edd6fb2](https://github.com/nicsuzor/academicOps/commit/edd6fb2ea9b353239256079071cff4fa7b49775b))
- **specs:** inventory instruction-authoring guidance and map consolidation into craft ([5157fab](https://github.com/nicsuzor/academicOps/commit/5157fabcbddd3fe592582d7472034f14dcc4e82b))
- **specs:** pc's recorded grants now include ssh ([570506a](https://github.com/nicsuzor/academicOps/commit/570506a2c9333633921f6a8507eaef9666785b24))
- **specs:** record q's allowed-tools row in the enforcement register ([7c4009d](https://github.com/nicsuzor/academicOps/commit/7c4009d08abe2b2c932102026b29acac7e643860))
- **specs:** update supervision-split to reference authoritative excalidraw map ([c577ee0](https://github.com/nicsuzor/academicOps/commit/c577ee073192d5de8f9444a08c78fc7164af4f26))
- **specs:** update supervision-split to reference authoritative excalidraw map ([7482d8c](https://github.com/nicsuzor/academicOps/commit/7482d8c841eb91c0b57fceaaa4d24e7de952b87e))
- **sync:** clarify sessions git-sync comment ([946cea0](https://github.com/nicsuzor/academicOps/commit/946cea02576b08fdfeb28541a20b651f748e1bd9))
- **sync:** clarify sessions git-sync comment for v0.9.1 ([7acf791](https://github.com/nicsuzor/academicOps/commit/7acf79155be13f349e1a9f0afa74112c86a10ea5))
- tighten specs governing tasks, workflow templates, PKB, and axioms ([cabd317](https://github.com/nicsuzor/academicOps/commit/cabd317515aa1de4370e6280fcaa06b481424758))
- tighten specs governing tasks, workflow templates, PKB, and axioms ([722f823](https://github.com/nicsuzor/academicOps/commit/722f82318ac14dcb27d287e772476a660b1faaa7))

### CI/CD

- run CI on release-line pushes and gate the tag publish on pytest ([#2557](https://github.com/nicsuzor/academicOps/issues/2557)) ([7b262d8](https://github.com/nicsuzor/academicOps/commit/7b262d88f9810706b12a889b654c6100541512d9))
- run PR Pipeline for pull requests based on agenttools ([2f59208](https://github.com/nicsuzor/academicOps/commit/2f59208a1ac0e0ee40657ef06eaf8072610e6f10))
- run PR Pipeline for pull requests based on agenttools ([56e8b56](https://github.com/nicsuzor/academicOps/commit/56e8b56a0d532753ed6543848cdeaf63a3edde01))

### Tests

- add mcpservers probe test agents scaffolding ([d8779dd](https://github.com/nicsuzor/academicOps/commit/d8779dd2ea9fab7096a0a86dbebc2aad5d5f464a))
- **orchestrate:** assert handlers.py only reaches for tracer attrs that exist ([86911ae](https://github.com/nicsuzor/academicOps/commit/86911ae79933b29f6b9edfcbb823c829a86f18f2))
- pin check_refs.py coverage of plugins/_/skills/**/_.md ([376e761](https://github.com/nicsuzor/academicOps/commit/376e761902537ca9a3fe8184cefed2d7db1f0207))
- pin check_refs.py coverage of plugins/_/skills/**/_.md ([84d3d6a](https://github.com/nicsuzor/academicOps/commit/84d3d6adc25bbd164ad7008098e06e3a6f88601c))
- **polecat:** assert staleness check still fires when image is genuinely behind canonical_head ([d14da75](https://github.com/nicsuzor/academicOps/commit/d14da757d79a287aac6c383181e54711d2b418a2))
- realign axiom-roster and honesty-gate tests with shipped behaviour ([078f88d](https://github.com/nicsuzor/academicOps/commit/078f88d3b3cb8dd5926acb698d176380fe451423))
- remove test_sixteen_simultaneous_evaluations_are_all_answered_in_parallel ([64d32db](https://github.com/nicsuzor/academicOps/commit/64d32db04fa1cf0645b46e880d8604728a2a2dd5))

### Miscellaneous

- delete 20 dead files across specs, plugins, lib, and tests ([0b0e090](https://github.com/nicsuzor/academicOps/commit/0b0e090cab93f44411db0ed34a12bed676be029b))
- delete plugins.disabled dead halves, dead PKB hook, and unship plugin tests ([4ca54c2](https://github.com/nicsuzor/academicOps/commit/4ca54c2375ed22c5d11e80749a96000555bc937e))
- **dev:** release 0.7.3 ([c302af8](https://github.com/nicsuzor/academicOps/commit/c302af8f8e8e0d69d7787a8d361145d87a2baaa3))
- **dev:** release 0.7.3 ([686935b](https://github.com/nicsuzor/academicOps/commit/686935b6399968e13c282fd9c526b6058da1c871))
- **dev:** release 0.7.3 ([5cf67b1](https://github.com/nicsuzor/academicOps/commit/5cf67b164013f825441c44cd36cf80558b09c642))
- **dev:** release 0.7.3 ([dc3dfe7](https://github.com/nicsuzor/academicOps/commit/dc3dfe7b61b127a82d9eafed87db3bc6277465a8))
- **dev:** release 0.8.0 ([66da32b](https://github.com/nicsuzor/academicOps/commit/66da32b6f167e928ef46cabaade51f732f964a3f))
- **dev:** release 0.8.0 ([114caea](https://github.com/nicsuzor/academicOps/commit/114caea4ffa10a2078a0d52780ad0dbd0021a154))
- **dev:** release 0.8.0 ([2c1512a](https://github.com/nicsuzor/academicOps/commit/2c1512a5a33ea357b4a1311198cc860ef0ed84b6))
- **dev:** release 0.8.1 ([32bd31d](https://github.com/nicsuzor/academicOps/commit/32bd31d1e70ddc48d4e2da8dc35439567f05da26))
- **dev:** release 0.8.1 ([568181d](https://github.com/nicsuzor/academicOps/commit/568181d037cd708efb6ec991cc79beef087d5a64))
- **dev:** release 0.9.0 ([6feaf31](https://github.com/nicsuzor/academicOps/commit/6feaf31708467ef9447fc1e64c48332becb837a0))
- **dev:** release 0.9.0 ([65a2602](https://github.com/nicsuzor/academicOps/commit/65a26022b4351c4fe64fca49fe5e19a1567339cb))
- **dev:** release 0.9.0 ([#2612](https://github.com/nicsuzor/academicOps/issues/2612)) ([2c4fb20](https://github.com/nicsuzor/academicOps/commit/2c4fb207906dc71db9247ef577fc97f52ebea8e2))
- **dev:** release 0.9.1 ([b7c4cf0](https://github.com/nicsuzor/academicOps/commit/b7c4cf026296ff4705db1034052fad88f6db6ac7))
- **dev:** release 0.9.1 ([778af49](https://github.com/nicsuzor/academicOps/commit/778af4987b5a206353dcb955df83ee47bb5e85f8))
- **dev:** release 0.9.1 ([2cffcf1](https://github.com/nicsuzor/academicOps/commit/2cffcf1fca205ae67fa92ee22d17fa2b8d49d540))
- **dev:** release 0.9.2 ([e1ba1cc](https://github.com/nicsuzor/academicOps/commit/e1ba1ccf1cf97cc0e2f6503a07bfeb75d2839cbb))
- **dev:** release 0.9.2 ([e0e21e7](https://github.com/nicsuzor/academicOps/commit/e0e21e7925bc948db5e279ffa012c572c47f8cbd))
- make pytest output more concise ([4133ea5](https://github.com/nicsuzor/academicOps/commit/4133ea570195d0e57aee166b53632f0b180f1595))
- pin next release to 0.10.0 ([40197e9](https://github.com/nicsuzor/academicOps/commit/40197e95090a8ea8b22dfb0608df3f181d3611e8))
- pin next release to 0.8.0 ([7479506](https://github.com/nicsuzor/academicOps/commit/747950634e0c8ef8e4160aeea07944df20f06f60))
- pin next release to 0.8.0 ([7dbc1b6](https://github.com/nicsuzor/academicOps/commit/7dbc1b654193c1d959d40ef7a8593d279d36915f))
- pin next release to 0.8.0 ([69a8d63](https://github.com/nicsuzor/academicOps/commit/69a8d6385a08200e0cc49de05e4f43d9652593c5))
- pin next release to 0.9.0 ([143bc24](https://github.com/nicsuzor/academicOps/commit/143bc24e23c0175a82a8be6602ceadce2430e839))
- **release:** release 0.9.3 ([#2613](https://github.com/nicsuzor/academicOps/issues/2613)) ([d59df31](https://github.com/nicsuzor/academicOps/commit/d59df31a1fdc267b3f2e264bff8f83140f76f5b7))
- **tests:** remove dead demo marker and addopts filter ([00ee458](https://github.com/nicsuzor/academicOps/commit/00ee458a8b5f5d5ee1cf1970aecda47b85ed61b8))
- **tests:** remove dead demo marker and addopts filter ([6fc9306](https://github.com/nicsuzor/academicOps/commit/6fc9306a7d1212aec405d6d40e287e54ff7638de))
- update uv.lock for release ([af981ba](https://github.com/nicsuzor/academicOps/commit/af981ba023644b819f1d5deeb58ad8a64bda0a4e))
- update uv.lock for release ([32d2e89](https://github.com/nicsuzor/academicOps/commit/32d2e89a3bd07905a501e49718c928b08b538c93))
- update uv.lock for release ([255a162](https://github.com/nicsuzor/academicOps/commit/255a16210578dc823f5ac1e946c6a654a0fcad6e))
- update uv.lock for release ([3b9c21f](https://github.com/nicsuzor/academicOps/commit/3b9c21faddf5835b4300272655adcd08a0bfbf51))
- update uv.lock for release ([04715f7](https://github.com/nicsuzor/academicOps/commit/04715f7a0343b182bb9c9f7311f464e3411571b3))
- update uv.lock for release ([583f3c7](https://github.com/nicsuzor/academicOps/commit/583f3c7c6db3d038c47ee4fb7ad039447a63cc16))
- update uv.lock for release ([b6a8632](https://github.com/nicsuzor/academicOps/commit/b6a863242a132fa5b4f71b635189cfaef12c7def))
- update uv.lock for release ([6e74cf5](https://github.com/nicsuzor/academicOps/commit/6e74cf55fe967a3de0fb2a7243820434eb6c47a0))

## [0.9.3](https://github.com/nicsuzor/academicOps/compare/v0.9.2...v0.9.3) (2026-09-09)

### Features

- agent build variants, polecat runner options, transcript caching, orchestration hooks & skills ([7e33d95](https://github.com/nicsuzor/academicOps/commit/7e33d95490818c4ac31dc460899d74c2cf248551))
- **analyst:** enforce canonical path resolution and ground-truth parity validation ([#1428](https://github.com/nicsuzor/academicOps/issues/1428), [#1429](https://github.com/nicsuzor/academicOps/issues/1429)) ([f4cea8e](https://github.com/nicsuzor/academicOps/commit/f4cea8e5fbfbb372211831c969c9e04e348c17d3))
- **aops:** make q, decompose, and brief skills idempotent ([6ba6a18](https://github.com/nicsuzor/academicOps/commit/6ba6a18804c5c38cf0303d96d9dd9605f4e8ca98))
- **build:** add OpenClaw client adapter and distribution target ([f51cf4f](https://github.com/nicsuzor/academicOps/commit/f51cf4fbffd57897a222030f9853b94e8e28c013))
- **craft:** encode research-adjudicated authoring standard with evidence base ([a40d819](https://github.com/nicsuzor/academicOps/commit/a40d819bc6e712351d10d53204bbce8616e4d972))
- default to james agent and restore --model flag ([ee62631](https://github.com/nicsuzor/academicOps/commit/ee626313b3a1b0d000d848abef5cba95e597f10f))
- **distribution:** add Claude and Gemini marketplace manifests for direct repository distribution ([ed255c3](https://github.com/nicsuzor/academicOps/commit/ed255c308d16a8c6c6177babfbb1e7d61529a7a3))
- **epistemics:** enforce subagent return contract and basis-gated negative claims ([42f6a06](https://github.com/nicsuzor/academicOps/commit/42f6a062514304c3c20038ad54455c77c4a3aca5))
- **epistemics:** enforce subagent return contract and basis-gated negative claims ([6e7a9e6](https://github.com/nicsuzor/academicOps/commit/6e7a9e6058a49c7129765f912db435b8a9cc290f))
- **gates:** implement pre-push/pre-PR task-body mandatory gate (closes [#583](https://github.com/nicsuzor/academicOps/issues/583)) ([c10a6bc](https://github.com/nicsuzor/academicOps/commit/c10a6bc48ccee9b8f9a7f34591886b9a29fe4db1))
- **hooks:** ground UserPromptSubmit in pkb search with fallback ([152d04f](https://github.com/nicsuzor/academicOps/commit/152d04fa2963a23d8831c300a53360657eacc657))
- **hooks:** ground UserPromptSubmit in pkb search with fallback ([9474539](https://github.com/nicsuzor/academicOps/commit/947453933abab30952c4cd83d23685d148e319cc))
- **ida:** document SSH dispatch path for pc, host from POLECAT_HOST ([129f987](https://github.com/nicsuzor/academicOps/commit/129f98794621e54faf9cbe7bbdc75098235434fd))
- **lint:** add no-em-dashes rule and autofix for no-horizontal-rules ([16bd6b1](https://github.com/nicsuzor/academicOps/commit/16bd6b1641c21de96502ffbe56b40f9dfc13e086))
- **orchestrate:** add minimal sara agent definition ([d8daa99](https://github.com/nicsuzor/academicOps/commit/d8daa999e01a647c02632b66adf57ccd1d26fdb0))
- **orchestrate:** add session id, datetime+tz, host, cwd to SessionStart hook ([aea98c1](https://github.com/nicsuzor/academicOps/commit/aea98c19a53c884465b5eff153393a8ddc0fc82d))
- **orchestrate:** add session id, datetime+tz, host, cwd to SessionStart hook ([952990a](https://github.com/nicsuzor/academicOps/commit/952990a2af71e031f91cb669bdbcc3d69b0d16b2))
- **orchestrate:** add session-trace skill for Phoenix span export ([3862271](https://github.com/nicsuzor/academicOps/commit/38622714a4e0ca96a9d4f9815cbfc7fd5cc45352))
- **orchestrate:** forced per-claim OTel verdict script + dispatch gate for Ida ([ebbd415](https://github.com/nicsuzor/academicOps/commit/ebbd4151c9eeeabc34071c90764d01e94e317188))
- **orchestrate:** forced per-claim OTel verdict script + dispatch gate for Ida ([e0f6601](https://github.com/nicsuzor/academicOps/commit/e0f660133effaa1bec4345f06a4cf7ced1faa529))
- **orchestrate:** session-trace skill -- export a session's Phoenix spans as trees, controller view, and contamination report ([e5b160f](https://github.com/nicsuzor/academicOps/commit/e5b160f0a2ee0bc0d0441f0d1741ad8a1384e270))
- **orchestrate:** ship premise check in skill, bake questions, and arm on PostToolBatch ([55d6447](https://github.com/nicsuzor/academicOps/commit/55d6447174b4f266960bcb1e7be8673a36cb3985))
- **orchestration:** codify dispatch notification semantics, branch provenance, and tracking bounds (Closes [#1496](https://github.com/nicsuzor/academicOps/issues/1496)) ([8a8fc53](https://github.com/nicsuzor/academicOps/commit/8a8fc5360fdc310c3a0dd8ef501316e7788a853c))
- **otel:** enrich spans with agent.id, parent.session_id, agent.name, and tool.call_id ([9245854](https://github.com/nicsuzor/academicOps/commit/9245854bbe36b1bf3167b5ffb415175773218c75))
- **pkb,orchestrate:** routine capture floor, pipeline re-cut, academic paper spine, pc timeout convention ([b6b2b33](https://github.com/nicsuzor/academicOps/commit/b6b2b3328f93e6e6fa21abeacb234e42c792edc7))
- **pkb:** add immediate PKB task update obligation to email workflows ([2fab33d](https://github.com/nicsuzor/academicOps/commit/2fab33d33df135d4cd2d7739fe57d7d6fe87b815))
- **pkb:** add immediate PKB task update obligation to email workflows ([3439d31](https://github.com/nicsuzor/academicOps/commit/3439d315bd2c77ce9b84a3c89249917a7d0b6d70))
- **pkb:** land current-state-only doctrine for task and note bodies ([310ab27](https://github.com/nicsuzor/academicOps/commit/310ab278cb0ad942827a8ad434bd120a267a3a1b))
- **pkb:** sharpen Discord executive briefing standard and ADHD accommodations ([6187d9d](https://github.com/nicsuzor/academicOps/commit/6187d9d55dde7c4485ff83f2a3020e427b61dd36))
- **pkb:** sharpen Discord executive briefing standard and ADHD accommodations ([034ecd2](https://github.com/nicsuzor/academicOps/commit/034ecd26c3f6d8410a13b4b46a645b9f8b2e29f2))
- **polecat:** add dynamic host port mapping (-P/--port) for container port 8080 ([5855111](https://github.com/nicsuzor/academicOps/commit/5855111823715ac12ddec80d0e67b8ba1e5f7565))
- **polecat:** container seed construction and detached launch ([86a3e8f](https://github.com/nicsuzor/academicOps/commit/86a3e8f9744b4cbd3d69868f30be7c3c34b5d752))
- **polecat:** container seed construction and detached launch ([a808bcc](https://github.com/nicsuzor/academicOps/commit/a808bcc439482171ba1ea8fdd739b641039dc792))
- **polecat:** define project aliases in polecat.yaml and auto-canonicalize across polecat and OTEL ([e459a35](https://github.com/nicsuzor/academicOps/commit/e459a351fd7ba77767b8d832f971ffe8dfa9261b))
- **polecat:** expose container port 8080 and publish dynamic host port by default ([a7130fc](https://github.com/nicsuzor/academicOps/commit/a7130fc45d30818ca86b5ce26c4daf818f513f79))
- **polecat:** forward GENAI_ENGINE_TRACE_ENDPOINT and protocol from env, set task identifier ([f9e3941](https://github.com/nicsuzor/academicOps/commit/f9e39418b7f7ced64fd2a39fafba92421d7d4f0b))
- **polecat:** implement remote freshness base-ref resolution ([480b4c7](https://github.com/nicsuzor/academicOps/commit/480b4c73d8873663b335fa82dfc8ddf1cd3d5c2c))
- **polecat:** polecat base-ref resolution and remote freshness ([e6a44a6](https://github.com/nicsuzor/academicOps/commit/e6a44a645f9850a469c2454ea48dc84c066ec526))
- **polecat:** provide option to mount shared scratch space at /scratch ([56dc12c](https://github.com/nicsuzor/academicOps/commit/56dc12c3b792104917bf088135b8591e4117a523))
- **polecat:** read configs in a DRY way from polecat.yaml with no env var fallback ([b78be37](https://github.com/nicsuzor/academicOps/commit/b78be3785a8576f9000495881775c255357037d1))
- **polecat:** resolve source branch from --branch, fallback to origin refs, and speed up clones with --no-checkout ([c45c28f](https://github.com/nicsuzor/academicOps/commit/c45c28f528d4bbcd46a0b0bb2d6551fa97a91042))
- **polecat:** set CLAUDE_CODE_ENABLE_TODO_TOOLS=1 in containers ([2ec494d](https://github.com/nicsuzor/academicOps/commit/2ec494da4187e1465aea5cfc8394d5d3abb05bb9))
- **polecat:** set CLAUDE_CODE_ENABLE_TODO_TOOLS=1 in containers ([30f7219](https://github.com/nicsuzor/academicOps/commit/30f7219da8b0ded87baf51bf2174a8caac113cd8))
- **polecat:** surface and warn on container image staleness ([e14a148](https://github.com/nicsuzor/academicOps/commit/e14a14837016edcd549aee9bdaf3c1ce933535c4))
- **pre-commit:** reinstall H39 horizontal rule prohibition and R5.6 orphan md gate ([a2b5d20](https://github.com/nicsuzor/academicOps/commit/a2b5d20efd10eeb3743369dcb80d72cba6bbd13a))
- **reconcile:** wire sent-mail ground-truth into the existing aged-task check ([8e55155](https://github.com/nicsuzor/academicOps/commit/8e55155ae0cccf49a23806acb4690a23e86bf5de))
- **reconcile:** wire sent-mail ground-truth into the existing aged-task check ([953f848](https://github.com/nicsuzor/academicOps/commit/953f8483a0223e958a0f9a7b9e86919471dc2cc5))
- rename priority to intent, establish scoring authority, and author pauli prioritisation doctrine ([#2555](https://github.com/nicsuzor/academicOps/issues/2555)) ([d0b3ab0](https://github.com/nicsuzor/academicOps/commit/d0b3ab0e1d849bb82d062ea2f26ab4ae1dbf0456))
- **rules:** add No Shitty NLP and Agentic-First Design project rule ([31daca2](https://github.com/nicsuzor/academicOps/commit/31daca21cd0160b9e9177686c781ff19c5444141))
- **rules:** add No Shitty NLP and Agentic-First Design project rule ([9f0e350](https://github.com/nicsuzor/academicOps/commit/9f0e350c6d6c9039fda355651016ca04728df578))
- **rules:** enforce no filesystem fallback and PKB target weight SSOT ([#2560](https://github.com/nicsuzor/academicOps/issues/2560)) ([f308383](https://github.com/nicsuzor/academicOps/commit/f308383287dba4536481251e951840054379d2e1))
- **scripts:** add 4-pane tmux launcher script for persistent named agents ([f9bdf4e](https://github.com/nicsuzor/academicOps/commit/f9bdf4e0d501977a1af297da67b66d68cde57983))
- **scripts:** add 4-pane tmux launcher script for persistent named agents ([e7d94d5](https://github.com/nicsuzor/academicOps/commit/e7d94d588fca388516ccf0ce21fbd4fa7a0a62f0))
- show otel tracing config in SessionStart hook ([15cabe5](https://github.com/nicsuzor/academicOps/commit/15cabe5d5f865044e8ce94afde80cf26f7cfa682))
- show plugin/pkb versions and injected files in SessionStart hook ([645f541](https://github.com/nicsuzor/academicOps/commit/645f541bd0eff9b3a2c2b2ee960acf23534f15f7))
- **spec:** establish task/filename naming standards, graph-relationship decisions, and canonical task body template ([c6c3ece](https://github.com/nicsuzor/academicOps/commit/c6c3ece8264810340b6874c07e84170ef145c5b2))
- **specs:** add short-form linked rule references to enforcement map column 1 ([69be526](https://github.com/nicsuzor/academicOps/commit/69be5264db843c19041d148f0d3762fd246e2771))
- **specs:** consolidate enforcement map with severity index and repo-local template ([8604815](https://github.com/nicsuzor/academicOps/commit/86048151447288e531ece0a52cd40ed4fc420ed0))
- **specs:** decouple underlying substantive norms from persona prompt carriers in enforcement map ([92ea759](https://github.com/nicsuzor/academicOps/commit/92ea7596439f784623b4de43dd536ed65740ad32))
- **telemetry:** leverage Phoenix MCP in debug skill and enforce trace endpoint in entrypoint ([b1119a3](https://github.com/nicsuzor/academicOps/commit/b1119a39841a7985ef9f8c65807185e2540e07ff))
- **templates:** add wf-decompose-knob, the subject half of the knob trial ([8caec12](https://github.com/nicsuzor/academicOps/commit/8caec12158eb49829f1ca6b19d1b00f219da000a))
- **templates:** add wf-decompose-trial, replacing the over-engineered knob ([781a5a6](https://github.com/nicsuzor/academicOps/commit/781a5a63a6649ade0263b1bccdca3294461ee2b1))
- **templates:** add wf-trial-critique generic blind-run fragment ([8aa63db](https://github.com/nicsuzor/academicOps/commit/8aa63dbbf460421de23f6c5dec6e16ce6e151a87))
- **tracing:** parent subagent traces hierarchically ([e48c2a4](https://github.com/nicsuzor/academicOps/commit/e48c2a410dd8a99cf0ea471ba17c26a861bea678))
- **transcripts:** replace legacy transcript pipeline with Phoenix OTel trace renderer ([4f9db74](https://github.com/nicsuzor/academicOps/commit/4f9db749d6f90b7f7c13d531fc97977e5ab150cb))
- **transcripts:** replace legacy transcript pipeline with Phoenix OTel trace renderer ([987f863](https://github.com/nicsuzor/academicOps/commit/987f863dee643742ed815a6ce975020258e7609c))
- **v0.9.1:** remove dist repo/branch distribution; distribute directly from repository ([233569e](https://github.com/nicsuzor/academicOps/commit/233569e6e88d5a9300925b62e5f6882d72ebc96c))
- **workflows:** archive composed workflow templates across tiers for v0.9 reset ([9abde0c](https://github.com/nicsuzor/academicOps/commit/9abde0ce53de6a35388458f573546a7015438a24))
- **workflows:** archive composed workflow templates across tiers for v0.9 reset ([fcfa5f7](https://github.com/nicsuzor/academicOps/commit/fcfa5f71a082f0ce40c06bb98d7ac1acd1d90bf6))

### Bug Fixes

- address review comments on PR [#2469](https://github.com/nicsuzor/academicOps/issues/2469) and resolve broken doc reference ([c4d4cec](https://github.com/nicsuzor/academicOps/commit/c4d4cec333cfa495faf03f507157bad93b3c61de))
- **agents,specs:** standardize agent frontmatter, reconcile authority spec, and cleanup docs ([5682508](https://github.com/nicsuzor/academicOps/commit/5682508d768ff45c7e87709ef6ba9c7edac799f7))
- **agents,specs:** standardize agent frontmatter, reconcile authority spec, and cleanup docs ([4951ada](https://github.com/nicsuzor/academicOps/commit/4951ada68dd8c6f815c02f8e352bf5c105f991a9))
- **agents:** add held-turn contract and absorb-only gap-flags to ida, forbid sleep barriers in james (closes [#2475](https://github.com/nicsuzor/academicOps/issues/2475), [#2476](https://github.com/nicsuzor/academicOps/issues/2476), [#2435](https://github.com/nicsuzor/academicOps/issues/2435)) ([#2550](https://github.com/nicsuzor/academicOps/issues/2550)) ([0c1180c](https://github.com/nicsuzor/academicOps/commit/0c1180c451e7f0d4e0668267705886c54f6cd6f4))
- **agents:** restore allowedTools, disallowedTools, and permissionMode in agent frontmatter ([88e8069](https://github.com/nicsuzor/academicOps/commit/88e80696381b03f35c394ce0eb53c4cf6e22b71d))
- **brief:** remove instructions to emit speculative review and sign-off nodes ([758413d](https://github.com/nicsuzor/academicOps/commit/758413dedfb4e64d9db31ad77e619d7ea57175a5))
- **brief:** run /q first if prompt arrives without task id ([1c7b9a4](https://github.com/nicsuzor/academicOps/commit/1c7b9a4df2199ed645295c9325ef6476744d8e6e))
- **build/agy:** omit tools frontmatter when no tools are specified ([403c97a](https://github.com/nicsuzor/academicOps/commit/403c97a9911b485a0065ad1683b91f64df0a7b29))
- **build/agy:** restore explicit tools vocabulary emission for agy agents ([c9b2d10](https://github.com/nicsuzor/academicOps/commit/c9b2d10d83dc3f394139e1e0d5d58d8e5054e755))
- **build/agy:** restrict agy accepted tools to registered set in container ([76c0af7](https://github.com/nicsuzor/academicOps/commit/76c0af74b8af8a5b8e5d79038fb74aee2991a7f9))
- **build:** add ListAgents to the tool_map vocabulary ([42bdb80](https://github.com/nicsuzor/academicOps/commit/42bdb80c9bc72bb7f670ed8f1ce3d9cce81c8ec2))
- **build:** add ListAgents to the tool_map vocabulary ([2e67764](https://github.com/nicsuzor/academicOps/commit/2e67764bc723b4add2a4d98f6e867483b009266d))
- **build:** omit mcpServers string list in agy agent frontmatter ([9edb529](https://github.com/nicsuzor/academicOps/commit/9edb52973f802a46dc38ec090054199c3b92e046))
- **build:** omit mcpServers string list in agy agent frontmatter ([f7f5335](https://github.com/nicsuzor/academicOps/commit/f7f53355d72ba2818caec4a23369e9eb7ea2734b))
- **build:** resolve orchestrate-to-aops migration fallout and client mcp splitting ([db35e96](https://github.com/nicsuzor/academicOps/commit/db35e96daa30a803c169d0c895fab26af1dc3805))
- **build:** stop baking PKB_MCP_URL into places that already resolve it live ([4fb84ec](https://github.com/nicsuzor/academicOps/commit/4fb84ecfae287b76f55a43e28416dbb35e7c53e0))
- **build:** stop patch-dev-mcp freezing PKB_MCP_URL into every dist ([f0b4c60](https://github.com/nicsuzor/academicOps/commit/f0b4c60055a32fbf911fdd981ff7000ca126d51f))
- **framework-gate:** rename bare human-approval to wf-human-approval ([3ffebf8](https://github.com/nicsuzor/academicOps/commit/3ffebf87b0c18c4905665a4e23fa702cd488db05))
- **framework-gate:** rename bare human-approval to wf-human-approval ([79ad733](https://github.com/nicsuzor/academicOps/commit/79ad733e816d1c94abb307a85ad33fa8c0738f38))
- **hearsay:** add status/provenance-first logic-check to hearsay.md and james.md:50 ([ae0b0af](https://github.com/nicsuzor/academicOps/commit/ae0b0af28e9aaa728a7ef7b4083b12f46a7ea499))
- **hearsay:** status/provenance-first logic-check ([#2570](https://github.com/nicsuzor/academicOps/issues/2570)) ([5c2326e](https://github.com/nicsuzor/academicOps/commit/5c2326ea47ada4dbf4cc7fd37519663c1da39a13))
- **hooks:** address review comments and make test suite green ([7d16446](https://github.com/nicsuzor/academicOps/commit/7d16446a4fc403d307a71622afa74536b2153e76))
- **hooks:** resolve pkb binary from PATH or hook cwd without hardcoded paths ([57be841](https://github.com/nicsuzor/academicOps/commit/57be841a90476a1e46a56e7c5540c1b93b79ce63))
- **ida:** give §2 an arrival-time contract -- state + action, not prohibition ([a8a0bcb](https://github.com/nicsuzor/academicOps/commit/a8a0bcb8262d600cd436fd054f8a695db629bc19))
- **ida:** give §2 an arrival-time contract -- state + action, not prohibition ([4ae7f3c](https://github.com/nicsuzor/academicOps/commit/4ae7f3c139c87262d6da3a3ecd3edf1927b90e60))
- **ida:** ssh -t must precede the destination in pc's attach command ([fde691d](https://github.com/nicsuzor/academicOps/commit/fde691d122dafe0820fce9cb1a59fa9f383baa64))
- **isp-orphans-bundle-s1:** retire pr-reviewer.agent.md, restore probes.md evidence, wire assumption_checks.py ([04379fa](https://github.com/nicsuzor/academicOps/commit/04379fa25a85bc4fb8cace9398fd59bfb4f8159d))
- **isp-orphans:** retire pr-reviewer.agent.md, restore probes.md evidence, wire assumption_checks.py ([5e2f9a0](https://github.com/nicsuzor/academicOps/commit/5e2f9a0aa41c93b2320c17cc47e42452625cffdc))
- **learn:** sharpen root-cause validity rules and remedy fit ([bac06a7](https://github.com/nicsuzor/academicOps/commit/bac06a7eb0fa28dd68002d0e853f9808dbf986cc))
- **learn:** sharpen root-cause validity rules and remedy fit ([884a96e](https://github.com/nicsuzor/academicOps/commit/884a96ed611b454dbe420c17b5f7411b2585fa5d))
- **lint:** make dprint the only markdown formatter, autofix house rules ([4b88f48](https://github.com/nicsuzor/academicOps/commit/4b88f4832ed000ebab7d7e900bb65ff68211bd27))
- **lint:** move the em-dash ban out of markdownlint into its own hook ([06d5bef](https://github.com/nicsuzor/academicOps/commit/06d5bef537ba84781a8a867ad2e0662ef736da3e))
- **orchestrate:** delete dead otel_tracer_core.py ([43ab64b](https://github.com/nicsuzor/academicOps/commit/43ab64b078ad73011f290c10519d2e07fc705982))
- **orchestrate:** fail-fast session.id, share root id with subagents, drop dead trace-inheritance machinery ([cde7211](https://github.com/nicsuzor/academicOps/commit/cde7211d2ffad8d3892bda573e61e46d42ec2837))
- **orchestrate:** guard agy_stop to the genuine end-of-turn payload ([9e5684c](https://github.com/nicsuzor/academicOps/commit/9e5684c49b1beefbf4dba0b2ca4abadfe7176a48))
- **orchestrate:** make OTel tracer hooks harness-agnostic, fix agy_tracer.discover_config ([c7f564a](https://github.com/nicsuzor/academicOps/commit/c7f564a64add8ff59b1133302eb14d67b2f9424c))
- **orchestrate:** remap agy PostInvocation to no-op, fix agy span parentage/kinds ([88564db](https://github.com/nicsuzor/academicOps/commit/88564dbcd9ce7cf6db1bb7e6bf74bfd234b14678))
- **otel:** add parent_span_id extraction to agy_tracer and fallback to transcriptPath ([eb66295](https://github.com/nicsuzor/academicOps/commit/eb66295e9885956db2d307b36acc73f2fd800606))
- **otel:** unify Phoenix project naming to academicOps, decouple task IDs, and purge legacy arthur attributes ([50ecb01](https://github.com/nicsuzor/academicOps/commit/50ecb01b47fe62b4db396671de5e0696856ef1ba))
- **otel:** unify Phoenix project naming to academicOps, decouple task IDs, and purge legacy arthur attributes ([fa8e4b6](https://github.com/nicsuzor/academicOps/commit/fa8e4b624325979d0a271e043a7266efb585235b))
- **pauli:** no meta-commentary or task links in bodies; route body writing through craft ([9ee8db5](https://github.com/nicsuzor/academicOps/commit/9ee8db5c962e49961ddd840beaa2bd44e39c0f34))
- **pauli:** task bodies enumerate outcomes and instruct rather than argue ([7efe017](https://github.com/nicsuzor/academicOps/commit/7efe017cfc9d7699dd2709eabf7b771d067398c8))
- **pc:** add pc to bashScopes to match allowedTools Bash(pc *) ([cf93b77](https://github.com/nicsuzor/academicOps/commit/cf93b772cd2afd5b60b4c7fcc5a3c887ebeda518))
- **pkb:** enforce two-step status mutation contract and forbid batch_update for demotions ([4caa9dc](https://github.com/nicsuzor/academicOps/commit/4caa9dc765a68a164fbfe0d77272c13d705c455d))
- **pkb:** enforce two-step status mutation contract and forbid batch_update for demotions ([87d44cc](https://github.com/nicsuzor/academicOps/commit/87d44cc049bfe414b283b7b9c8c628a6a3190a6c))
- **pkb:** let hydrate and dump reach PKB via the pkb CLI, not just MCP ([42e492d](https://github.com/nicsuzor/academicOps/commit/42e492dd046ed8b35a38294f8c51e2fe894a714f))
- **pkb:** reconcile must record merged PRs as settled and never re-open human decisions ([1bc49a9](https://github.com/nicsuzor/academicOps/commit/1bc49a9a3ce9ce0e6286627bbfc8cda2a5446ec9))
- **pkb:** reconcile must record merged PRs as settled and never re-open human decisions ([5ba0c8d](https://github.com/nicsuzor/academicOps/commit/5ba0c8d7316d7db62a2269f9d7d809ea601e7ce3))
- **pkb:** remove direct status (blocked) write paths and enforce derived blocks edges ([a443356](https://github.com/nicsuzor/academicOps/commit/a443356c089decd9477852b7ba9851f683ea1c90))
- **pkb:** remove direct status (blocked) write paths and enforce derived blocks edges ([43aff84](https://github.com/nicsuzor/academicOps/commit/43aff84a6011348aa250fa02a7ddecf4d3d89f86))
- **pkb:** remove pkb_context references from q and brief skills ([ebbb9fc](https://github.com/nicsuzor/academicOps/commit/ebbb9fc51e82e773d1d3546eccf22e7def73b802))
- **pkb:** remove pkb_context references from q and brief skills ([e443f64](https://github.com/nicsuzor/academicOps/commit/e443f642e9d10f54f699dac4b8263824bf24823f))
- **polecat/permissions:** grant unrestricted permissions and fix session_start handler ([6e4ef8a](https://github.com/nicsuzor/academicOps/commit/6e4ef8aa247a05c7151380a7e7621be045b3aed4))
- **polecat:** anchor staleness check to canonical HEAD, not clone base_sha ([8b58052](https://github.com/nicsuzor/academicOps/commit/8b580528dbb7e39b2f4b228b203948378e1452df))
- **polecat:** default to not including --agent flag ([6e44e39](https://github.com/nicsuzor/academicOps/commit/6e44e3942112ff3ea08ed7814cc8459e02bc3f5e))
- **polecat:** implement rule 3 and fail-closed base-ref resolution ([3891f41](https://github.com/nicsuzor/academicOps/commit/3891f41a1e00e055ec7ad0b37a803a67d19dedda))
- **polecat:** keep credential values off the docker command line ([cce3c16](https://github.com/nicsuzor/academicOps/commit/cce3c1613f4ba165f7d0291c17477c545f34868e))
- **polecat:** keep credential values off the docker command line ([84d1b76](https://github.com/nicsuzor/academicOps/commit/84d1b76da862a1bf909630715b227443652d83ea))
- **polecat:** seed /aops:pull, not /pkb:pull, in container launch ([6dd392e](https://github.com/nicsuzor/academicOps/commit/6dd392e35cb430d6149c160d3d85216b38a8b375))
- **polecat:** seed /aops:pull, not /pkb:pull, in container launch ([edc8598](https://github.com/nicsuzor/academicOps/commit/edc859826456d2a767ba540c1c8b499326340688))
- **polecat:** STALE_LOCAL_BUILD fires on missed release, not any commit diff ([6c6ad92](https://github.com/nicsuzor/academicOps/commit/6c6ad92159505c26747a47f65f70385e5b66f23f))
- **polecat:** STALE_LOCAL_BUILD fires on missed release, not any commit diff ([d346d3e](https://github.com/nicsuzor/academicOps/commit/d346d3e1dbe0e510d58d765c5767c74419465db5))
- **polecat:** staleness check disagrees with docker-build about 'current' ([3d5e3a6](https://github.com/nicsuzor/academicOps/commit/3d5e3a6f4f14b333fa87285ee3335c62059a5c72))
- **polecat:** stop the new tests leaking real credentials, require run_env ([caaf8f9](https://github.com/nicsuzor/academicOps/commit/caaf8f948792c0bc7aee21359d686874314c1f71))
- **polecat:** target worktree base HEAD for push/PRs and forward base branch env ([96a8673](https://github.com/nicsuzor/academicOps/commit/96a8673910558a9516c1ab0a0586a1e0f714a2fc))
- **polecat:** widen mapping annotation in _resolve_section_env to Mapping ([8787ab3](https://github.com/nicsuzor/academicOps/commit/8787ab31c511cdf722dcd790551f00eb88f3f2ba))
- **polecat:** widen mapping annotation in _resolve_section_env to Mapping ([538c5c6](https://github.com/nicsuzor/academicOps/commit/538c5c63dd37df463c6b0f6958b8f2f3202f8a79))
- prohibit direct runtime plugin edits and add strategic-review spec (closes [#2390](https://github.com/nicsuzor/academicOps/issues/2390), [#2424](https://github.com/nicsuzor/academicOps/issues/2424)) ([18dab11](https://github.com/nicsuzor/academicOps/commit/18dab1109144121d6dd8e9a6472cb920bd3ad112))
- prohibit direct runtime plugin edits and add strategic-review spec (closes [#2390](https://github.com/nicsuzor/academicOps/issues/2390), [#2424](https://github.com/nicsuzor/academicOps/issues/2424)) ([7c23503](https://github.com/nicsuzor/academicOps/commit/7c2350332466519c6d02d9b50d7b3a901167fecb))
- **refs:** correct plugins/pkb references to plugins/aops-core and set PKB_MCP_URL in test_detached_mode ([ce13f51](https://github.com/nicsuzor/academicOps/commit/ce13f5163104fec74026c2066118110713c6e510))
- **refs:** make `make lint` green on v0.9.1 ([#2558](https://github.com/nicsuzor/academicOps/issues/2558)) ([d1657d7](https://github.com/nicsuzor/academicOps/commit/d1657d7bbc59498ad73eefc652958c678aa681dc))
- **refs:** repoint stale plugins/rbg/pyproject.toml references ([f973352](https://github.com/nicsuzor/academicOps/commit/f9733529f0cd3c28ea224fc3bde155f8ad989c2a))
- **refs:** update plugins/aops-core paths to plugins/aops in ida-supervision-migration.md ([d8555a9](https://github.com/nicsuzor/academicOps/commit/d8555a99206a37d397a6b24320a84b64bbf03926))
- repair test-suite fallout from PR [#2498](https://github.com/nicsuzor/academicOps/issues/2498)'s ida-into-pkb merge ([d51eaad](https://github.com/nicsuzor/academicOps/commit/d51eaadb6891a4b713577772f5061ad705f120d7))
- repair test-suite fallout from PR [#2498](https://github.com/nicsuzor/academicOps/issues/2498)'s ida-into-pkb merge ([9460558](https://github.com/nicsuzor/academicOps/commit/94605582dd0c2b241fc6b20598fa9bb0872b8c02))
- **scripts:** launch named agents from WSL host with docker exec for containerized roles ([bfa0633](https://github.com/nicsuzor/academicOps/commit/bfa0633000fb4e545c64eea3c2656e3283e2ca0e))
- **security:** reinstate Layer 2 commit-time secret backstop ([e085c36](https://github.com/nicsuzor/academicOps/commit/e085c3671112947a2affd0fe8f21d3680b97c8df))
- **security:** reinstate Layer 2 commit-time secret backstop ([bcb1744](https://github.com/nicsuzor/academicOps/commit/bcb174468cc23788838f421b9136425e4731c185))
- **skills:** harden brief and q skills against nine verified defects and adopt ideal brief spec ([1659c27](https://github.com/nicsuzor/academicOps/commit/1659c2754f2399473784f4413ce99f5d563a306f))
- **skills:** remove non-canonical task status mandates ([cff3388](https://github.com/nicsuzor/academicOps/commit/cff33881a0c62008ab23dd1a9779d19a52523148))
- **skills:** remove non-canonical task status mandates ([1a39e5b](https://github.com/nicsuzor/academicOps/commit/1a39e5b2c6f03b5507ee8c16b270d24ed76b0093))
- **skills:** use on-PATH polecat executable in polecat launcher skill ([d590475](https://github.com/nicsuzor/academicOps/commit/d590475e6757f7fabd3e1df2a540504d5ba48449))
- **skills:** use on-PATH polecat executable in polecat launcher skill ([6ada336](https://github.com/nicsuzor/academicOps/commit/6ada33622c318564f92f450a79b47af557538411))
- spare HTML numeric metrics from redaction; update agent-authority spec (closes [#2406](https://github.com/nicsuzor/academicOps/issues/2406), [#2397](https://github.com/nicsuzor/academicOps/issues/2397), [#2407](https://github.com/nicsuzor/academicOps/issues/2407)) ([#2546](https://github.com/nicsuzor/academicOps/issues/2546)) ([bc58389](https://github.com/nicsuzor/academicOps/commit/bc583894c7d0f2e11845a9b06da35ba81be36a72))
- **specs:** correct drifted line citations and unbacked rows in ENFORCEMENT-MAP.md ([1d90c2e](https://github.com/nicsuzor/academicOps/commit/1d90c2e2798724475d67aa486fb3f5730092707e))
- **specs:** correct drifted line citations and unbacked rows in ENFORCEMENT-MAP.md ([ddea2c7](https://github.com/nicsuzor/academicOps/commit/ddea2c717a8b123e923e93591a29ad1d0c0ceb61))
- **specs:** update prompt-hydration spec status from implemented to proposed (closes [#2439](https://github.com/nicsuzor/academicOps/issues/2439)) ([1125cd4](https://github.com/nicsuzor/academicOps/commit/1125cd43eed8a3a3be2635dd661cc09160083087))
- **specs:** update prompt-hydration spec status from implemented to proposed (closes [#2439](https://github.com/nicsuzor/academicOps/issues/2439)) ([6af2a74](https://github.com/nicsuzor/academicOps/commit/6af2a74315561176911b2cdcba5156815040da7a))
- **specs:** update supervision-split spec with shipped supervised-development doctrine (closes [#2415](https://github.com/nicsuzor/academicOps/issues/2415)) ([1db8690](https://github.com/nicsuzor/academicOps/commit/1db8690104ce651a8dc42eccf981820d19b28422))
- **specs:** update supervision-split spec with shipped supervised-development doctrine (closes [#2415](https://github.com/nicsuzor/academicOps/issues/2415)) ([92a2a5f](https://github.com/nicsuzor/academicOps/commit/92a2a5fa0bf813f47a9d8fe14e970bc7def475c3))
- **templates:** daemon contradiction, Excalidraw dedupe, frontmatter, false parser claim ([1222eb7](https://github.com/nicsuzor/academicOps/commit/1222eb718e3b03994991cbda8ce3b69ce2fcda0c))
- **templates:** resolve daemon contradiction, dedupe Excalidraw mechanics, close frontmatter, fix false parser claim ([e570a79](https://github.com/nicsuzor/academicOps/commit/e570a797fe39af8f097eb639e7e4549113be8330))
- **templates:** resolve wf-brief-composition-verify contradiction and dead refs ([bc08cd8](https://github.com/nicsuzor/academicOps/commit/bc08cd8ff605c48029945ecf7c1b06c9df1a5f1b))
- **templates:** resolve wf-brief-composition-verify contradiction and dead refs ([0fc1676](https://github.com/nicsuzor/academicOps/commit/0fc1676cc96ac541e6ee7d206f110bcf4d7491de))
- **tests:** set PKB_MCP_URL in test_image_staleness base mocks ([b4345b7](https://github.com/nicsuzor/academicOps/commit/b4345b7174b0abc7581ca6eaa426ccb87227c663))
- **tracing:** forward all GENAI_ENGINE env vars on polecat and launchd ([e862e73](https://github.com/nicsuzor/academicOps/commit/e862e733b07b6c21559880cffd8566b02fe314fd))
- **transcripts:** address PR [#2470](https://github.com/nicsuzor/academicOps/issues/2470) review comments on trace markdown and CLI modes ([a8083df](https://github.com/nicsuzor/academicOps/commit/a8083df757bfd88ce446866451672215727d228d))
- **transcripts:** redact quoted secrets with spaces, escaped quotes, and fullwidth colons (closes [#2405](https://github.com/nicsuzor/academicOps/issues/2405)) ([#2547](https://github.com/nicsuzor/academicOps/issues/2547)) ([df585d6](https://github.com/nicsuzor/academicOps/commit/df585d6d9dbb2a7388e5c7f72aafc06e5141a410))
- untrack otel.txt, patch.diff, tests/test_cope.py.orig ([ff911a6](https://github.com/nicsuzor/academicOps/commit/ff911a69066c11183e092f5a20e9ba676b710316))
- update broken references post-skill-reorganization and allow historical spec paths ([1f959a5](https://github.com/nicsuzor/academicOps/commit/1f959a5b0652982ca90942fd0242097c38ade7a6))
- update broken references post-skill-reorganization and allow historical spec paths ([ec0c186](https://github.com/nicsuzor/academicOps/commit/ec0c186189b3cc886bb90a2fd37654665ebf0efc))
- **workflows:** restore 10 workflow templates to universal tier and resolve duplicate pairs ([4937d42](https://github.com/nicsuzor/academicOps/commit/4937d4278690339abe9cca0e0aa9cc6a5e9b52c7))

### Code Refactoring

- **build:** expect &lt;name&gt;.&lt;client&gt;.md instead of &lt;name&gt;.md.&lt;client&gt; ([75bc6ed](https://github.com/nicsuzor/academicOps/commit/75bc6edb62648609e3cad83b2be171d0169c44f5))
- **craft:** ship craft as a generic plugin skill ([ac2e4dd](https://github.com/nicsuzor/academicOps/commit/ac2e4dde3acf8adbb5983894f85aed2b178f2495))
- **debug:** dedupe Phoenix span-store facts into lib/, split debug SKILL.md ([ba47aae](https://github.com/nicsuzor/academicOps/commit/ba47aae3caf3bf551293aa8655a73bed2f918ae0))
- **debug:** dedupe Phoenix span-store facts, split debug SKILL.md ([08d2644](https://github.com/nicsuzor/academicOps/commit/08d26446dd8cea2a9fcd483fa7a5e8ce77869ed6))
- **dist:** remove dist branch distribution; distribute directly from repository ([16cdf26](https://github.com/nicsuzor/academicOps/commit/16cdf26e5d9a7537a86b5aa201dbddd5b433e95e))
- **learn:** revoke the /learn skill's remedy authority ([f737376](https://github.com/nicsuzor/academicOps/commit/f737376dbdc1f1482c02af665c0a7aa190a4dd62))
- **learn:** revoke the skill's remedy authority ([18f958c](https://github.com/nicsuzor/academicOps/commit/18f958c5b39e2046daba599f4fb1e66c806601d5))
- **packaging:** rename pkb plugin back to aops-core ([8a8b4a7](https://github.com/nicsuzor/academicOps/commit/8a8b4a794bcc49d70c44b1aebac005889dca80d5))
- **pkb:** rewrite brief skill to ideal-task-brief spec ([8371ad9](https://github.com/nicsuzor/academicOps/commit/8371ad9734ddb2e7e79fba0c8f2ca2bd32af8c5f))
- **plugins:** merge orchestrate plugin into aops ([2de5739](https://github.com/nicsuzor/academicOps/commit/2de5739796a5099a98baf63f4752a33562fcb7df))
- **skills:** update reconcile and consolidation to call /q for repositioning and deduplicate instructions ([5efa385](https://github.com/nicsuzor/academicOps/commit/5efa3859786bcc94cb7a2a1c7eab2ab80ba6c102))
- **skills:** update reconcile and consolidation to call /q for repositioning and deduplicate instructions by reference ([d372767](https://github.com/nicsuzor/academicOps/commit/d3727674348bda225118ba410a158515f255e7d2))
- **workflows:** restructure the universal template library ([512c430](https://github.com/nicsuzor/academicOps/commit/512c4306370d3677787f1268222fd5f47aafb96e))

### Documentation

- **core:** remove container field-test requirement from CORE.md ([24f6e6a](https://github.com/nicsuzor/academicOps/commit/24f6e6ac3ac303f613893605f9e7a928c3d71ca6))
- **core:** require a live-client field test, owned by marsha, for every plugin change ([1e6af5c](https://github.com/nicsuzor/academicOps/commit/1e6af5c8f14db31e966fa993d3628be429424ba9))
- cull agent-authority, dead references, and prose-pinning tests ([16981ef](https://github.com/nicsuzor/academicOps/commit/16981ef1c204436ac6d1fc0394bc1b73b053c93e))
- **debug skill:** add subagent lifecycle correlation recipes to Phoenix forensics ([035dcb7](https://github.com/nicsuzor/academicOps/commit/035dcb79781e28ec951b4bed6c26d3e0eca2ed7d))
- **debug:** record agy tool-vocabulary contract, fix MCP scoring, add live-fix-loop ([bb905fb](https://github.com/nicsuzor/academicOps/commit/bb905fb8aa7318b46ae68627aec2bfc240be287d))
- delete instruction-authoring guidance craft now owns ([460f71a](https://github.com/nicsuzor/academicOps/commit/460f71a5270338719792df3f218eb51fe04a4367))
- **enforcement-map:** correct stale polecat invocation citation ([b94e4b2](https://github.com/nicsuzor/academicOps/commit/b94e4b2ef39d78fea756f743abfe7ac2de8cda1d))
- **enforcement:** reorder bands and promote canonical escalation ladder ([8c5b972](https://github.com/nicsuzor/academicOps/commit/8c5b9721c809664f0a2a2c1b4282ff001b2e6177))
- **enforcement:** reorder bands and promote canonical escalation ladder ([6a5f2d0](https://github.com/nicsuzor/academicOps/commit/6a5f2d0d688731487773e46d6b9cc60a86887c8c))
- fix install/config claim and hook wiring drift in ARCHITECTURE.md ([8782095](https://github.com/nicsuzor/academicOps/commit/878209599a2af4716a7779ad9731be5587fba580))
- fix install/config claim and hook wiring drift in ARCHITECTURE.md ([f9be314](https://github.com/nicsuzor/academicOps/commit/f9be314123ae8925f879e0b89355dec39626db3e))
- **ida,sara:** establish dispatch boundary between Ida and Sara ([1786df5](https://github.com/nicsuzor/academicOps/commit/1786df55464bdccea630a6aafbde086bd9dcafb6))
- **ida,sara:** establish dispatch boundary between Ida and Sara ([fb2fe11](https://github.com/nicsuzor/academicOps/commit/fb2fe11b6cf8aef99027e82c49a757cb2624d61c))
- **ida:** add subagent return channel rule to dispatch workflow ([a25692b](https://github.com/nicsuzor/academicOps/commit/a25692bcb6e63d955db0ef2b52768dc7ae5ac037))
- **ida:** add subagent return channel rule to dispatch workflow ([bccd1cd](https://github.com/nicsuzor/academicOps/commit/bccd1cdbaf5eeaa5fbf3bdfb46d7ced62a5ac241))
- **james:** make agent naming an obligation, not advice ([65ddb54](https://github.com/nicsuzor/academicOps/commit/65ddb542fcaae02711bc252408c2b8a52414ab21))
- **james:** make agent naming an obligation, not advice ([d2c44af](https://github.com/nicsuzor/academicOps/commit/d2c44af9cf1c4c409350e534e52382a836ecd870))
- **pkb:** mark daily-skill spec as superseded by the PKB daily-note template ([23278b0](https://github.com/nicsuzor/academicOps/commit/23278b02650dc76c8adf291ec1cdbe9115d5b26e))
- **polecat:** add engineering design spec for base-ref resolution ([db8a832](https://github.com/nicsuzor/academicOps/commit/db8a832865a4030bc9fef2f3159db7b54f0103e2))
- radically simplify 27 instruction and spec files under the craft standard ([da70baa](https://github.com/nicsuzor/academicOps/commit/da70baae332d7c2cdd62f83e67710c781d39dea5))
- repoint dangling refs and reconcile stale claims in shipped surfaces ([b7acc3e](https://github.com/nicsuzor/academicOps/commit/b7acc3ee17a8d591e844de7e5129ab8f54f1f837))
- repoint dangling refs and reconcile stale claims in shipped surfaces ([11db986](https://github.com/nicsuzor/academicOps/commit/11db986919958e89f5337bb89451c5a92c324dd8))
- second craft wave -- cut 11.4k lines across skills, agents, and specs ([b4c5174](https://github.com/nicsuzor/academicOps/commit/b4c5174a02efbc5c5ed9722b48d9bb61408342ce))
- **session-trace:** update skill instructions to search sessions by short slug ([6731095](https://github.com/nicsuzor/academicOps/commit/6731095e182aa384b48cf61822ece8ca22b27565))
- **specs:** document allowedTools/hooks/memory/initialPrompt as valid agent frontmatter ([edd6fb2](https://github.com/nicsuzor/academicOps/commit/edd6fb2ea9b353239256079071cff4fa7b49775b))
- **specs:** inventory instruction-authoring guidance and map consolidation into craft ([5157fab](https://github.com/nicsuzor/academicOps/commit/5157fabcbddd3fe592582d7472034f14dcc4e82b))
- **specs:** pc's recorded grants now include ssh ([570506a](https://github.com/nicsuzor/academicOps/commit/570506a2c9333633921f6a8507eaef9666785b24))
- **specs:** record q's allowed-tools row in the enforcement register ([7c4009d](https://github.com/nicsuzor/academicOps/commit/7c4009d08abe2b2c932102026b29acac7e643860))
- **specs:** update supervision-split to reference authoritative excalidraw map ([c577ee0](https://github.com/nicsuzor/academicOps/commit/c577ee073192d5de8f9444a08c78fc7164af4f26))
- **specs:** update supervision-split to reference authoritative excalidraw map ([7482d8c](https://github.com/nicsuzor/academicOps/commit/7482d8c841eb91c0b57fceaaa4d24e7de952b87e))
- **sync:** clarify sessions git-sync comment ([946cea0](https://github.com/nicsuzor/academicOps/commit/946cea02576b08fdfeb28541a20b651f748e1bd9))
- **sync:** clarify sessions git-sync comment for v0.9.1 ([7acf791](https://github.com/nicsuzor/academicOps/commit/7acf79155be13f349e1a9f0afa74112c86a10ea5))
- tighten specs governing tasks, workflow templates, PKB, and axioms ([cabd317](https://github.com/nicsuzor/academicOps/commit/cabd317515aa1de4370e6280fcaa06b481424758))
- tighten specs governing tasks, workflow templates, PKB, and axioms ([722f823](https://github.com/nicsuzor/academicOps/commit/722f82318ac14dcb27d287e772476a660b1faaa7))

### CI/CD

- run CI on release-line pushes and gate the tag publish on pytest ([#2557](https://github.com/nicsuzor/academicOps/issues/2557)) ([7b262d8](https://github.com/nicsuzor/academicOps/commit/7b262d88f9810706b12a889b654c6100541512d9))
- run PR Pipeline for pull requests based on agenttools ([2f59208](https://github.com/nicsuzor/academicOps/commit/2f59208a1ac0e0ee40657ef06eaf8072610e6f10))
- run PR Pipeline for pull requests based on agenttools ([56e8b56](https://github.com/nicsuzor/academicOps/commit/56e8b56a0d532753ed6543848cdeaf63a3edde01))

### Tests

- add mcpservers probe test agents scaffolding ([d8779dd](https://github.com/nicsuzor/academicOps/commit/d8779dd2ea9fab7096a0a86dbebc2aad5d5f464a))
- **orchestrate:** assert handlers.py only reaches for tracer attrs that exist ([86911ae](https://github.com/nicsuzor/academicOps/commit/86911ae79933b29f6b9edfcbb823c829a86f18f2))
- pin check_refs.py coverage of plugins/_/skills/**/_.md ([376e761](https://github.com/nicsuzor/academicOps/commit/376e761902537ca9a3fe8184cefed2d7db1f0207))
- pin check_refs.py coverage of plugins/_/skills/**/_.md ([84d3d6a](https://github.com/nicsuzor/academicOps/commit/84d3d6adc25bbd164ad7008098e06e3a6f88601c))
- **polecat:** assert staleness check still fires when image is genuinely behind canonical_head ([d14da75](https://github.com/nicsuzor/academicOps/commit/d14da757d79a287aac6c383181e54711d2b418a2))
- realign axiom-roster and honesty-gate tests with shipped behaviour ([078f88d](https://github.com/nicsuzor/academicOps/commit/078f88d3b3cb8dd5926acb698d176380fe451423))
- remove test_sixteen_simultaneous_evaluations_are_all_answered_in_parallel ([64d32db](https://github.com/nicsuzor/academicOps/commit/64d32db04fa1cf0645b46e880d8604728a2a2dd5))

### Miscellaneous

- delete 20 dead files across specs, plugins, lib, and tests ([0b0e090](https://github.com/nicsuzor/academicOps/commit/0b0e090cab93f44411db0ed34a12bed676be029b))
- delete plugins.disabled dead halves, dead PKB hook, and unship plugin tests ([4ca54c2](https://github.com/nicsuzor/academicOps/commit/4ca54c2375ed22c5d11e80749a96000555bc937e))
- **dev:** release 0.7.3 ([c302af8](https://github.com/nicsuzor/academicOps/commit/c302af8f8e8e0d69d7787a8d361145d87a2baaa3))
- **dev:** release 0.7.3 ([686935b](https://github.com/nicsuzor/academicOps/commit/686935b6399968e13c282fd9c526b6058da1c871))
- **dev:** release 0.7.3 ([5cf67b1](https://github.com/nicsuzor/academicOps/commit/5cf67b164013f825441c44cd36cf80558b09c642))
- **dev:** release 0.7.3 ([dc3dfe7](https://github.com/nicsuzor/academicOps/commit/dc3dfe7b61b127a82d9eafed87db3bc6277465a8))
- **dev:** release 0.8.0 ([66da32b](https://github.com/nicsuzor/academicOps/commit/66da32b6f167e928ef46cabaade51f732f964a3f))
- **dev:** release 0.8.0 ([114caea](https://github.com/nicsuzor/academicOps/commit/114caea4ffa10a2078a0d52780ad0dbd0021a154))
- **dev:** release 0.8.0 ([2c1512a](https://github.com/nicsuzor/academicOps/commit/2c1512a5a33ea357b4a1311198cc860ef0ed84b6))
- **dev:** release 0.8.1 ([32bd31d](https://github.com/nicsuzor/academicOps/commit/32bd31d1e70ddc48d4e2da8dc35439567f05da26))
- **dev:** release 0.8.1 ([568181d](https://github.com/nicsuzor/academicOps/commit/568181d037cd708efb6ec991cc79beef087d5a64))
- **dev:** release 0.9.0 ([6feaf31](https://github.com/nicsuzor/academicOps/commit/6feaf31708467ef9447fc1e64c48332becb837a0))
- **dev:** release 0.9.0 ([65a2602](https://github.com/nicsuzor/academicOps/commit/65a26022b4351c4fe64fca49fe5e19a1567339cb))
- **dev:** release 0.9.1 ([b7c4cf0](https://github.com/nicsuzor/academicOps/commit/b7c4cf026296ff4705db1034052fad88f6db6ac7))
- **dev:** release 0.9.1 ([778af49](https://github.com/nicsuzor/academicOps/commit/778af4987b5a206353dcb955df83ee47bb5e85f8))
- **dev:** release 0.9.1 ([2cffcf1](https://github.com/nicsuzor/academicOps/commit/2cffcf1fca205ae67fa92ee22d17fa2b8d49d540))
- **dev:** release 0.9.2 ([e1ba1cc](https://github.com/nicsuzor/academicOps/commit/e1ba1ccf1cf97cc0e2f6503a07bfeb75d2839cbb))
- **dev:** release 0.9.2 ([e0e21e7](https://github.com/nicsuzor/academicOps/commit/e0e21e7925bc948db5e279ffa012c572c47f8cbd))
- make pytest output more concise ([4133ea5](https://github.com/nicsuzor/academicOps/commit/4133ea570195d0e57aee166b53632f0b180f1595))
- pin next release to 0.8.0 ([7479506](https://github.com/nicsuzor/academicOps/commit/747950634e0c8ef8e4160aeea07944df20f06f60))
- pin next release to 0.8.0 ([7dbc1b6](https://github.com/nicsuzor/academicOps/commit/7dbc1b654193c1d959d40ef7a8593d279d36915f))
- pin next release to 0.8.0 ([69a8d63](https://github.com/nicsuzor/academicOps/commit/69a8d6385a08200e0cc49de05e4f43d9652593c5))
- pin next release to 0.9.0 ([143bc24](https://github.com/nicsuzor/academicOps/commit/143bc24e23c0175a82a8be6602ceadce2430e839))
- **tests:** remove dead demo marker and addopts filter ([00ee458](https://github.com/nicsuzor/academicOps/commit/00ee458a8b5f5d5ee1cf1970aecda47b85ed61b8))
- **tests:** remove dead demo marker and addopts filter ([6fc9306](https://github.com/nicsuzor/academicOps/commit/6fc9306a7d1212aec405d6d40e287e54ff7638de))
- update uv.lock for release ([af981ba](https://github.com/nicsuzor/academicOps/commit/af981ba023644b819f1d5deeb58ad8a64bda0a4e))
- update uv.lock for release ([32d2e89](https://github.com/nicsuzor/academicOps/commit/32d2e89a3bd07905a501e49718c928b08b538c93))
- update uv.lock for release ([255a162](https://github.com/nicsuzor/academicOps/commit/255a16210578dc823f5ac1e946c6a654a0fcad6e))
- update uv.lock for release ([3b9c21f](https://github.com/nicsuzor/academicOps/commit/3b9c21faddf5835b4300272655adcd08a0bfbf51))
- update uv.lock for release ([04715f7](https://github.com/nicsuzor/academicOps/commit/04715f7a0343b182bb9c9f7311f464e3411571b3))
- update uv.lock for release ([583f3c7](https://github.com/nicsuzor/academicOps/commit/583f3c7c6db3d038c47ee4fb7ad039447a63cc16))
- update uv.lock for release ([b6a8632](https://github.com/nicsuzor/academicOps/commit/b6a863242a132fa5b4f71b635189cfaef12c7def))
- update uv.lock for release ([6e74cf5](https://github.com/nicsuzor/academicOps/commit/6e74cf55fe967a3de0fb2a7243820434eb6c47a0))

## [0.9.2](https://github.com/nicsuzor/academicOps/compare/v0.9.1...v0.9.2) (2026-09-04)

### Features

- **dispatch:** add aops sandbox kit and move kits to lib/kits ([9d9c866](https://github.com/nicsuzor/academicOps/commit/9d9c866535a834e2a0193c840e74f796f38cfe1a))
- **hooks:** ground UserPromptSubmit in pkb search with fallback ([152d04f](https://github.com/nicsuzor/academicOps/commit/152d04fa2963a23d8831c300a53360657eacc657))
- **hooks:** ground UserPromptSubmit in pkb search with fallback ([9474539](https://github.com/nicsuzor/academicOps/commit/947453933abab30952c4cd83d23685d148e319cc))

### Bug Fixes

- **build:** resolve orchestrate-to-aops migration fallout and client mcp splitting ([4bbaa22](https://github.com/nicsuzor/academicOps/commit/4bbaa222270b57e6d908b068ba426b896241ebe6))
- **build:** ship kits from lib/kits, not lib/polecat/kits ([d5113e3](https://github.com/nicsuzor/academicOps/commit/d5113e379b6c1424ece7cc501bbd8776ffefcda2))
- **hooks:** address review comments and make test suite green ([7d16446](https://github.com/nicsuzor/academicOps/commit/7d16446a4fc403d307a71622afa74536b2153e76))
- **hooks:** resolve pkb binary from PATH or hook cwd without hardcoded paths ([57be841](https://github.com/nicsuzor/academicOps/commit/57be841a90476a1e46a56e7c5540c1b93b79ce63))
- **kits:** put agy on a PATH the sandbox agent user can reach ([06530ca](https://github.com/nicsuzor/academicOps/commit/06530cad5c10a6458f073137c04dee7e3c0ecd1a))
- resolve review comments, restore tooling dependencies, and align test suite ([3075275](https://github.com/nicsuzor/academicOps/commit/3075275dff775f03e5ecafd91456380c8fd1593c))

### Documentation

- enforce task branch naming, container naming after branch, and single PR ([1c10ed7](https://github.com/nicsuzor/academicOps/commit/1c10ed7d6e62f935693474809ff79f1f558e663d))

### Miscellaneous

- **dev:** release 0.9.1 ([b7c4cf0](https://github.com/nicsuzor/academicOps/commit/b7c4cf026296ff4705db1034052fad88f6db6ac7))
- update uv.lock for release ([32d2e89](https://github.com/nicsuzor/academicOps/commit/32d2e89a3bd07905a501e49718c928b08b538c93))

## [0.9.1](https://github.com/nicsuzor/academicOps/compare/v0.9.0...v0.9.1) (2026-09-03)

### Features

- **analyst:** enforce canonical path resolution and ground-truth parity validation ([#1428](https://github.com/nicsuzor/academicOps/issues/1428), [#1429](https://github.com/nicsuzor/academicOps/issues/1429)) ([f4cea8e](https://github.com/nicsuzor/academicOps/commit/f4cea8e5fbfbb372211831c969c9e04e348c17d3))
- **aops:** make q, decompose, and brief skills idempotent ([6ba6a18](https://github.com/nicsuzor/academicOps/commit/6ba6a18804c5c38cf0303d96d9dd9605f4e8ca98))
- **build:** add OpenClaw client adapter and distribution target ([f51cf4f](https://github.com/nicsuzor/academicOps/commit/f51cf4fbffd57897a222030f9853b94e8e28c013))
- **craft:** encode research-adjudicated authoring standard with evidence base ([a40d819](https://github.com/nicsuzor/academicOps/commit/a40d819bc6e712351d10d53204bbce8616e4d972))
- default to james agent and restore --model flag ([ee62631](https://github.com/nicsuzor/academicOps/commit/ee626313b3a1b0d000d848abef5cba95e597f10f))
- **distribution:** add Claude and Gemini marketplace manifests for direct repository distribution ([ed255c3](https://github.com/nicsuzor/academicOps/commit/ed255c308d16a8c6c6177babfbb1e7d61529a7a3))
- **gates:** implement pre-push/pre-PR task-body mandatory gate (closes [#583](https://github.com/nicsuzor/academicOps/issues/583)) ([c10a6bc](https://github.com/nicsuzor/academicOps/commit/c10a6bc48ccee9b8f9a7f34591886b9a29fe4db1))
- **lint:** add no-em-dashes rule and autofix for no-horizontal-rules ([16bd6b1](https://github.com/nicsuzor/academicOps/commit/16bd6b1641c21de96502ffbe56b40f9dfc13e086))
- **orchestrate:** add minimal sara agent definition ([d8daa99](https://github.com/nicsuzor/academicOps/commit/d8daa999e01a647c02632b66adf57ccd1d26fdb0))
- **orchestrate:** forced per-claim OTel verdict script + dispatch gate for Ida ([ebbd415](https://github.com/nicsuzor/academicOps/commit/ebbd4151c9eeeabc34071c90764d01e94e317188))
- **orchestrate:** forced per-claim OTel verdict script + dispatch gate for Ida ([e0f6601](https://github.com/nicsuzor/academicOps/commit/e0f660133effaa1bec4345f06a4cf7ced1faa529))
- **orchestrate:** ship premise check in skill, bake questions, and arm on PostToolBatch ([55d6447](https://github.com/nicsuzor/academicOps/commit/55d6447174b4f266960bcb1e7be8673a36cb3985))
- **otel:** enrich spans with agent.id, parent.session_id, agent.name, and tool.call_id ([9245854](https://github.com/nicsuzor/academicOps/commit/9245854bbe36b1bf3167b5ffb415175773218c75))
- **pkb:** land current-state-only doctrine for task and note bodies ([310ab27](https://github.com/nicsuzor/academicOps/commit/310ab278cb0ad942827a8ad434bd120a267a3a1b))
- **polecat:** container seed construction and detached launch ([86a3e8f](https://github.com/nicsuzor/academicOps/commit/86a3e8f9744b4cbd3d69868f30be7c3c34b5d752))
- **polecat:** container seed construction and detached launch ([a808bcc](https://github.com/nicsuzor/academicOps/commit/a808bcc439482171ba1ea8fdd739b641039dc792))
- **polecat:** define project aliases in polecat.yaml and auto-canonicalize across polecat and OTEL ([e459a35](https://github.com/nicsuzor/academicOps/commit/e459a351fd7ba77767b8d832f971ffe8dfa9261b))
- **polecat:** polecat base-ref resolution and remote freshness ([e6a44a6](https://github.com/nicsuzor/academicOps/commit/e6a44a645f9850a469c2454ea48dc84c066ec526))
- **polecat:** provide option to mount shared scratch space at /scratch ([56dc12c](https://github.com/nicsuzor/academicOps/commit/56dc12c3b792104917bf088135b8591e4117a523))
- **polecat:** surface and warn on container image staleness ([e14a148](https://github.com/nicsuzor/academicOps/commit/e14a14837016edcd549aee9bdaf3c1ce933535c4))
- **reconcile:** wire sent-mail ground-truth into the existing aged-task check ([8e55155](https://github.com/nicsuzor/academicOps/commit/8e55155ae0cccf49a23806acb4690a23e86bf5de))
- **reconcile:** wire sent-mail ground-truth into the existing aged-task check ([953f848](https://github.com/nicsuzor/academicOps/commit/953f8483a0223e958a0f9a7b9e86919471dc2cc5))
- rename priority to intent, establish scoring authority, and author pauli prioritisation doctrine ([#2555](https://github.com/nicsuzor/academicOps/issues/2555)) ([d0b3ab0](https://github.com/nicsuzor/academicOps/commit/d0b3ab0e1d849bb82d062ea2f26ab4ae1dbf0456))
- **rules:** add No Shitty NLP and Agentic-First Design project rule ([31daca2](https://github.com/nicsuzor/academicOps/commit/31daca21cd0160b9e9177686c781ff19c5444141))
- **rules:** enforce no filesystem fallback and PKB target weight SSOT ([#2560](https://github.com/nicsuzor/academicOps/issues/2560)) ([f308383](https://github.com/nicsuzor/academicOps/commit/f308383287dba4536481251e951840054379d2e1))
- **scripts:** add 4-pane tmux launcher script for persistent named agents ([f9bdf4e](https://github.com/nicsuzor/academicOps/commit/f9bdf4e0d501977a1af297da67b66d68cde57983))
- **scripts:** add 4-pane tmux launcher script for persistent named agents ([e7d94d5](https://github.com/nicsuzor/academicOps/commit/e7d94d588fca388516ccf0ce21fbd4fa7a0a62f0))
- show otel tracing config in SessionStart hook ([15cabe5](https://github.com/nicsuzor/academicOps/commit/15cabe5d5f865044e8ce94afde80cf26f7cfa682))
- show plugin/pkb versions and injected files in SessionStart hook ([645f541](https://github.com/nicsuzor/academicOps/commit/645f541bd0eff9b3a2c2b2ee960acf23534f15f7))
- **spec:** establish task/filename naming standards, graph-relationship decisions, and canonical task body template ([c6c3ece](https://github.com/nicsuzor/academicOps/commit/c6c3ece8264810340b6874c07e84170ef145c5b2))
- **specs:** add short-form linked rule references to enforcement map column 1 ([69be526](https://github.com/nicsuzor/academicOps/commit/69be5264db843c19041d148f0d3762fd246e2771))
- **specs:** consolidate enforcement map with severity index and repo-local template ([8604815](https://github.com/nicsuzor/academicOps/commit/86048151447288e531ece0a52cd40ed4fc420ed0))
- **specs:** decouple underlying substantive norms from persona prompt carriers in enforcement map ([92ea759](https://github.com/nicsuzor/academicOps/commit/92ea7596439f784623b4de43dd536ed65740ad32))
- **tracing:** parent subagent traces hierarchically ([e48c2a4](https://github.com/nicsuzor/academicOps/commit/e48c2a410dd8a99cf0ea471ba17c26a861bea678))
- **v0.9.1:** remove dist repo/branch distribution; distribute directly from repository ([233569e](https://github.com/nicsuzor/academicOps/commit/233569e6e88d5a9300925b62e5f6882d72ebc96c))
- **workflows:** archive composed workflow templates across tiers for v0.9 reset ([9abde0c](https://github.com/nicsuzor/academicOps/commit/9abde0ce53de6a35388458f573546a7015438a24))
- **workflows:** archive composed workflow templates across tiers for v0.9 reset ([fcfa5f7](https://github.com/nicsuzor/academicOps/commit/fcfa5f71a082f0ce40c06bb98d7ac1acd1d90bf6))

### Bug Fixes

- **agents:** add held-turn contract and absorb-only gap-flags to ida, forbid sleep barriers in james (closes [#2475](https://github.com/nicsuzor/academicOps/issues/2475), [#2476](https://github.com/nicsuzor/academicOps/issues/2476), [#2435](https://github.com/nicsuzor/academicOps/issues/2435)) ([#2550](https://github.com/nicsuzor/academicOps/issues/2550)) ([0c1180c](https://github.com/nicsuzor/academicOps/commit/0c1180c451e7f0d4e0668267705886c54f6cd6f4))
- **brief:** remove instructions to emit speculative review and sign-off nodes ([758413d](https://github.com/nicsuzor/academicOps/commit/758413dedfb4e64d9db31ad77e619d7ea57175a5))
- **brief:** run /q first if prompt arrives without task id ([1c7b9a4](https://github.com/nicsuzor/academicOps/commit/1c7b9a4df2199ed645295c9325ef6476744d8e6e))
- **framework-gate:** rename bare human-approval to wf-human-approval ([3ffebf8](https://github.com/nicsuzor/academicOps/commit/3ffebf87b0c18c4905665a4e23fa702cd488db05))
- **framework-gate:** rename bare human-approval to wf-human-approval ([79ad733](https://github.com/nicsuzor/academicOps/commit/79ad733e816d1c94abb307a85ad33fa8c0738f38))
- **hearsay:** add status/provenance-first logic-check to hearsay.md and james.md:50 ([ae0b0af](https://github.com/nicsuzor/academicOps/commit/ae0b0af28e9aaa728a7ef7b4083b12f46a7ea499))
- **hearsay:** status/provenance-first logic-check ([#2570](https://github.com/nicsuzor/academicOps/issues/2570)) ([5c2326e](https://github.com/nicsuzor/academicOps/commit/5c2326ea47ada4dbf4cc7fd37519663c1da39a13))
- **isp-orphans-bundle-s1:** retire pr-reviewer.agent.md, restore probes.md evidence, wire assumption_checks.py ([04379fa](https://github.com/nicsuzor/academicOps/commit/04379fa25a85bc4fb8cace9398fd59bfb4f8159d))
- **isp-orphans:** retire pr-reviewer.agent.md, restore probes.md evidence, wire assumption_checks.py ([5e2f9a0](https://github.com/nicsuzor/academicOps/commit/5e2f9a0aa41c93b2320c17cc47e42452625cffdc))
- **learn:** sharpen root-cause validity rules and remedy fit ([bac06a7](https://github.com/nicsuzor/academicOps/commit/bac06a7eb0fa28dd68002d0e853f9808dbf986cc))
- **learn:** sharpen root-cause validity rules and remedy fit ([884a96e](https://github.com/nicsuzor/academicOps/commit/884a96ed611b454dbe420c17b5f7411b2585fa5d))
- **lint:** make dprint the only markdown formatter, autofix house rules ([4b88f48](https://github.com/nicsuzor/academicOps/commit/4b88f4832ed000ebab7d7e900bb65ff68211bd27))
- **lint:** move the em-dash ban out of markdownlint into its own hook ([06d5bef](https://github.com/nicsuzor/academicOps/commit/06d5bef537ba84781a8a867ad2e0662ef736da3e))
- **otel:** add parent_span_id extraction to agy_tracer and fallback to transcriptPath ([eb66295](https://github.com/nicsuzor/academicOps/commit/eb66295e9885956db2d307b36acc73f2fd800606))
- **otel:** unify Phoenix project naming to academicOps, decouple task IDs, and purge legacy arthur attributes ([50ecb01](https://github.com/nicsuzor/academicOps/commit/50ecb01b47fe62b4db396671de5e0696856ef1ba))
- **otel:** unify Phoenix project naming to academicOps, decouple task IDs, and purge legacy arthur attributes ([fa8e4b6](https://github.com/nicsuzor/academicOps/commit/fa8e4b624325979d0a271e043a7266efb585235b))
- **pauli:** no meta-commentary or task links in bodies; route body writing through craft ([9ee8db5](https://github.com/nicsuzor/academicOps/commit/9ee8db5c962e49961ddd840beaa2bd44e39c0f34))
- **pauli:** task bodies enumerate outcomes and instruct rather than argue ([7efe017](https://github.com/nicsuzor/academicOps/commit/7efe017cfc9d7699dd2709eabf7b771d067398c8))
- **pkb:** enforce two-step status mutation contract and forbid batch_update for demotions ([4caa9dc](https://github.com/nicsuzor/academicOps/commit/4caa9dc765a68a164fbfe0d77272c13d705c455d))
- **pkb:** enforce two-step status mutation contract and forbid batch_update for demotions ([87d44cc](https://github.com/nicsuzor/academicOps/commit/87d44cc049bfe414b283b7b9c8c628a6a3190a6c))
- **pkb:** remove direct status (blocked) write paths and enforce derived blocks edges ([a443356](https://github.com/nicsuzor/academicOps/commit/a443356c089decd9477852b7ba9851f683ea1c90))
- **pkb:** remove direct status (blocked) write paths and enforce derived blocks edges ([43aff84](https://github.com/nicsuzor/academicOps/commit/43aff84a6011348aa250fa02a7ddecf4d3d89f86))
- **polecat:** anchor staleness check to canonical HEAD, not clone base_sha ([8b58052](https://github.com/nicsuzor/academicOps/commit/8b580528dbb7e39b2f4b228b203948378e1452df))
- **polecat:** seed /aops:pull, not /pkb:pull, in container launch ([6dd392e](https://github.com/nicsuzor/academicOps/commit/6dd392e35cb430d6149c160d3d85216b38a8b375))
- **polecat:** seed /aops:pull, not /pkb:pull, in container launch ([edc8598](https://github.com/nicsuzor/academicOps/commit/edc859826456d2a767ba540c1c8b499326340688))
- **polecat:** STALE_LOCAL_BUILD fires on missed release, not any commit diff ([6c6ad92](https://github.com/nicsuzor/academicOps/commit/6c6ad92159505c26747a47f65f70385e5b66f23f))
- **polecat:** STALE_LOCAL_BUILD fires on missed release, not any commit diff ([d346d3e](https://github.com/nicsuzor/academicOps/commit/d346d3e1dbe0e510d58d765c5767c74419465db5))
- **polecat:** staleness check disagrees with docker-build about 'current' ([3d5e3a6](https://github.com/nicsuzor/academicOps/commit/3d5e3a6f4f14b333fa87285ee3335c62059a5c72))
- **polecat:** target worktree base HEAD for push/PRs and forward base branch env ([96a8673](https://github.com/nicsuzor/academicOps/commit/96a8673910558a9516c1ab0a0586a1e0f714a2fc))
- prohibit direct runtime plugin edits and add strategic-review spec (closes [#2390](https://github.com/nicsuzor/academicOps/issues/2390), [#2424](https://github.com/nicsuzor/academicOps/issues/2424)) ([18dab11](https://github.com/nicsuzor/academicOps/commit/18dab1109144121d6dd8e9a6472cb920bd3ad112))
- prohibit direct runtime plugin edits and add strategic-review spec (closes [#2390](https://github.com/nicsuzor/academicOps/issues/2390), [#2424](https://github.com/nicsuzor/academicOps/issues/2424)) ([7c23503](https://github.com/nicsuzor/academicOps/commit/7c2350332466519c6d02d9b50d7b3a901167fecb))
- **refs:** correct plugins/pkb references to plugins/aops-core and set PKB_MCP_URL in test_detached_mode ([ce13f51](https://github.com/nicsuzor/academicOps/commit/ce13f5163104fec74026c2066118110713c6e510))
- **refs:** make `make lint` green on v0.9.1 ([#2558](https://github.com/nicsuzor/academicOps/issues/2558)) ([d1657d7](https://github.com/nicsuzor/academicOps/commit/d1657d7bbc59498ad73eefc652958c678aa681dc))
- **refs:** update plugins/aops-core paths to plugins/aops in ida-supervision-migration.md ([d8555a9](https://github.com/nicsuzor/academicOps/commit/d8555a99206a37d397a6b24320a84b64bbf03926))
- repair test-suite fallout from PR [#2498](https://github.com/nicsuzor/academicOps/issues/2498)'s ida-into-pkb merge ([d51eaad](https://github.com/nicsuzor/academicOps/commit/d51eaadb6891a4b713577772f5061ad705f120d7))
- **scripts:** launch named agents from WSL host with docker exec for containerized roles ([bfa0633](https://github.com/nicsuzor/academicOps/commit/bfa0633000fb4e545c64eea3c2656e3283e2ca0e))
- **security:** reinstate Layer 2 commit-time secret backstop ([e085c36](https://github.com/nicsuzor/academicOps/commit/e085c3671112947a2affd0fe8f21d3680b97c8df))
- **security:** reinstate Layer 2 commit-time secret backstop ([bcb1744](https://github.com/nicsuzor/academicOps/commit/bcb174468cc23788838f421b9136425e4731c185))
- **skills:** harden brief and q skills against nine verified defects and adopt ideal brief spec ([1659c27](https://github.com/nicsuzor/academicOps/commit/1659c2754f2399473784f4413ce99f5d563a306f))
- **skills:** remove non-canonical task status mandates ([cff3388](https://github.com/nicsuzor/academicOps/commit/cff33881a0c62008ab23dd1a9779d19a52523148))
- **skills:** use on-PATH polecat executable in polecat launcher skill ([d590475](https://github.com/nicsuzor/academicOps/commit/d590475e6757f7fabd3e1df2a540504d5ba48449))
- **skills:** use on-PATH polecat executable in polecat launcher skill ([6ada336](https://github.com/nicsuzor/academicOps/commit/6ada33622c318564f92f450a79b47af557538411))
- spare HTML numeric metrics from redaction; update agent-authority spec (closes [#2406](https://github.com/nicsuzor/academicOps/issues/2406), [#2397](https://github.com/nicsuzor/academicOps/issues/2397), [#2407](https://github.com/nicsuzor/academicOps/issues/2407)) ([#2546](https://github.com/nicsuzor/academicOps/issues/2546)) ([bc58389](https://github.com/nicsuzor/academicOps/commit/bc583894c7d0f2e11845a9b06da35ba81be36a72))
- **specs:** correct drifted line citations and unbacked rows in ENFORCEMENT-MAP.md ([1d90c2e](https://github.com/nicsuzor/academicOps/commit/1d90c2e2798724475d67aa486fb3f5730092707e))
- **specs:** correct drifted line citations and unbacked rows in ENFORCEMENT-MAP.md ([ddea2c7](https://github.com/nicsuzor/academicOps/commit/ddea2c717a8b123e923e93591a29ad1d0c0ceb61))
- **specs:** update prompt-hydration spec status from implemented to proposed (closes [#2439](https://github.com/nicsuzor/academicOps/issues/2439)) ([1125cd4](https://github.com/nicsuzor/academicOps/commit/1125cd43eed8a3a3be2635dd661cc09160083087))
- **specs:** update prompt-hydration spec status from implemented to proposed (closes [#2439](https://github.com/nicsuzor/academicOps/issues/2439)) ([6af2a74](https://github.com/nicsuzor/academicOps/commit/6af2a74315561176911b2cdcba5156815040da7a))
- **specs:** update supervision-split spec with shipped supervised-development doctrine (closes [#2415](https://github.com/nicsuzor/academicOps/issues/2415)) ([1db8690](https://github.com/nicsuzor/academicOps/commit/1db8690104ce651a8dc42eccf981820d19b28422))
- **specs:** update supervision-split spec with shipped supervised-development doctrine (closes [#2415](https://github.com/nicsuzor/academicOps/issues/2415)) ([92a2a5f](https://github.com/nicsuzor/academicOps/commit/92a2a5fa0bf813f47a9d8fe14e970bc7def475c3))
- **templates:** daemon contradiction, Excalidraw dedupe, frontmatter, false parser claim ([1222eb7](https://github.com/nicsuzor/academicOps/commit/1222eb718e3b03994991cbda8ce3b69ce2fcda0c))
- **templates:** resolve daemon contradiction, dedupe Excalidraw mechanics, close frontmatter, fix false parser claim ([e570a79](https://github.com/nicsuzor/academicOps/commit/e570a797fe39af8f097eb639e7e4549113be8330))
- **templates:** resolve wf-brief-composition-verify contradiction and dead refs ([bc08cd8](https://github.com/nicsuzor/academicOps/commit/bc08cd8ff605c48029945ecf7c1b06c9df1a5f1b))
- **templates:** resolve wf-brief-composition-verify contradiction and dead refs ([0fc1676](https://github.com/nicsuzor/academicOps/commit/0fc1676cc96ac541e6ee7d206f110bcf4d7491de))
- **tests:** set PKB_MCP_URL in test_image_staleness base mocks ([b4345b7](https://github.com/nicsuzor/academicOps/commit/b4345b7174b0abc7581ca6eaa426ccb87227c663))
- **tracing:** forward all GENAI_ENGINE env vars on polecat and launchd ([e862e73](https://github.com/nicsuzor/academicOps/commit/e862e733b07b6c21559880cffd8566b02fe314fd))
- **transcripts:** redact quoted secrets with spaces, escaped quotes, and fullwidth colons (closes [#2405](https://github.com/nicsuzor/academicOps/issues/2405)) ([#2547](https://github.com/nicsuzor/academicOps/issues/2547)) ([df585d6](https://github.com/nicsuzor/academicOps/commit/df585d6d9dbb2a7388e5c7f72aafc06e5141a410))
- update broken references post-skill-reorganization and allow historical spec paths ([1f959a5](https://github.com/nicsuzor/academicOps/commit/1f959a5b0652982ca90942fd0242097c38ade7a6))
- update broken references post-skill-reorganization and allow historical spec paths ([ec0c186](https://github.com/nicsuzor/academicOps/commit/ec0c186189b3cc886bb90a2fd37654665ebf0efc))
- **workflows:** restore 10 workflow templates to universal tier and resolve duplicate pairs ([4937d42](https://github.com/nicsuzor/academicOps/commit/4937d4278690339abe9cca0e0aa9cc6a5e9b52c7))

### Code Refactoring

- **craft:** ship craft as a generic plugin skill ([ac2e4dd](https://github.com/nicsuzor/academicOps/commit/ac2e4dde3acf8adbb5983894f85aed2b178f2495))
- **debug:** dedupe Phoenix span-store facts into lib/, split debug SKILL.md ([ba47aae](https://github.com/nicsuzor/academicOps/commit/ba47aae3caf3bf551293aa8655a73bed2f918ae0))
- **debug:** dedupe Phoenix span-store facts, split debug SKILL.md ([08d2644](https://github.com/nicsuzor/academicOps/commit/08d26446dd8cea2a9fcd483fa7a5e8ce77869ed6))
- **dist:** remove dist branch distribution; distribute directly from repository ([16cdf26](https://github.com/nicsuzor/academicOps/commit/16cdf26e5d9a7537a86b5aa201dbddd5b433e95e))
- **learn:** revoke the /learn skill's remedy authority ([f737376](https://github.com/nicsuzor/academicOps/commit/f737376dbdc1f1482c02af665c0a7aa190a4dd62))
- **learn:** revoke the skill's remedy authority ([18f958c](https://github.com/nicsuzor/academicOps/commit/18f958c5b39e2046daba599f4fb1e66c806601d5))
- **packaging:** rename pkb plugin back to aops-core ([8a8b4a7](https://github.com/nicsuzor/academicOps/commit/8a8b4a794bcc49d70c44b1aebac005889dca80d5))
- **pkb:** rewrite brief skill to ideal-task-brief spec ([8371ad9](https://github.com/nicsuzor/academicOps/commit/8371ad9734ddb2e7e79fba0c8f2ca2bd32af8c5f))
- **plugins:** merge orchestrate plugin into aops ([2de5739](https://github.com/nicsuzor/academicOps/commit/2de5739796a5099a98baf63f4752a33562fcb7df))
- **skills:** update reconcile and consolidation to call /q for repositioning and deduplicate instructions ([5efa385](https://github.com/nicsuzor/academicOps/commit/5efa3859786bcc94cb7a2a1c7eab2ab80ba6c102))
- **skills:** update reconcile and consolidation to call /q for repositioning and deduplicate instructions by reference ([d372767](https://github.com/nicsuzor/academicOps/commit/d3727674348bda225118ba410a158515f255e7d2))
- **workflows:** restructure the universal template library ([512c430](https://github.com/nicsuzor/academicOps/commit/512c4306370d3677787f1268222fd5f47aafb96e))

### Documentation

- cull agent-authority, dead references, and prose-pinning tests ([16981ef](https://github.com/nicsuzor/academicOps/commit/16981ef1c204436ac6d1fc0394bc1b73b053c93e))
- delete instruction-authoring guidance craft now owns ([460f71a](https://github.com/nicsuzor/academicOps/commit/460f71a5270338719792df3f218eb51fe04a4367))
- **enforcement-map:** correct stale polecat invocation citation ([b94e4b2](https://github.com/nicsuzor/academicOps/commit/b94e4b2ef39d78fea756f743abfe7ac2de8cda1d))
- **enforcement:** reorder bands and promote canonical escalation ladder ([6a5f2d0](https://github.com/nicsuzor/academicOps/commit/6a5f2d0d688731487773e46d6b9cc60a86887c8c))
- fix install/config claim and hook wiring drift in ARCHITECTURE.md ([8782095](https://github.com/nicsuzor/academicOps/commit/878209599a2af4716a7779ad9731be5587fba580))
- fix install/config claim and hook wiring drift in ARCHITECTURE.md ([f9be314](https://github.com/nicsuzor/academicOps/commit/f9be314123ae8925f879e0b89355dec39626db3e))
- **ida,sara:** establish dispatch boundary between Ida and Sara ([1786df5](https://github.com/nicsuzor/academicOps/commit/1786df55464bdccea630a6aafbde086bd9dcafb6))
- **ida,sara:** establish dispatch boundary between Ida and Sara ([fb2fe11](https://github.com/nicsuzor/academicOps/commit/fb2fe11b6cf8aef99027e82c49a757cb2624d61c))
- radically simplify 27 instruction and spec files under the craft standard ([da70baa](https://github.com/nicsuzor/academicOps/commit/da70baae332d7c2cdd62f83e67710c781d39dea5))
- repoint dangling refs and reconcile stale claims in shipped surfaces ([b7acc3e](https://github.com/nicsuzor/academicOps/commit/b7acc3ee17a8d591e844de7e5129ab8f54f1f837))
- repoint dangling refs and reconcile stale claims in shipped surfaces ([11db986](https://github.com/nicsuzor/academicOps/commit/11db986919958e89f5337bb89451c5a92c324dd8))
- second craft wave -- cut 11.4k lines across skills, agents, and specs ([b4c5174](https://github.com/nicsuzor/academicOps/commit/b4c5174a02efbc5c5ed9722b48d9bb61408342ce))
- **specs:** inventory instruction-authoring guidance and map consolidation into craft ([5157fab](https://github.com/nicsuzor/academicOps/commit/5157fabcbddd3fe592582d7472034f14dcc4e82b))
- **specs:** update supervision-split to reference authoritative excalidraw map ([c577ee0](https://github.com/nicsuzor/academicOps/commit/c577ee073192d5de8f9444a08c78fc7164af4f26))
- **specs:** update supervision-split to reference authoritative excalidraw map ([7482d8c](https://github.com/nicsuzor/academicOps/commit/7482d8c841eb91c0b57fceaaa4d24e7de952b87e))
- **sync:** clarify sessions git-sync comment ([946cea0](https://github.com/nicsuzor/academicOps/commit/946cea02576b08fdfeb28541a20b651f748e1bd9))
- **sync:** clarify sessions git-sync comment for v0.9.1 ([7acf791](https://github.com/nicsuzor/academicOps/commit/7acf79155be13f349e1a9f0afa74112c86a10ea5))
- tighten specs governing tasks, workflow templates, PKB, and axioms ([cabd317](https://github.com/nicsuzor/academicOps/commit/cabd317515aa1de4370e6280fcaa06b481424758))
- tighten specs governing tasks, workflow templates, PKB, and axioms ([722f823](https://github.com/nicsuzor/academicOps/commit/722f82318ac14dcb27d287e772476a660b1faaa7))

### CI/CD

- run CI on release-line pushes and gate the tag publish on pytest ([#2557](https://github.com/nicsuzor/academicOps/issues/2557)) ([7b262d8](https://github.com/nicsuzor/academicOps/commit/7b262d88f9810706b12a889b654c6100541512d9))

### Tests

- **orchestrate:** assert handlers.py only reaches for tracer attrs that exist ([86911ae](https://github.com/nicsuzor/academicOps/commit/86911ae79933b29f6b9edfcbb823c829a86f18f2))
- pin check_refs.py coverage of plugins/_/skills/**/_.md ([376e761](https://github.com/nicsuzor/academicOps/commit/376e761902537ca9a3fe8184cefed2d7db1f0207))
- pin check_refs.py coverage of plugins/_/skills/**/_.md ([84d3d6a](https://github.com/nicsuzor/academicOps/commit/84d3d6adc25bbd164ad7008098e06e3a6f88601c))
- **polecat:** assert staleness check still fires when image is genuinely behind canonical_head ([d14da75](https://github.com/nicsuzor/academicOps/commit/d14da757d79a287aac6c383181e54711d2b418a2))
- realign axiom-roster and honesty-gate tests with shipped behaviour ([078f88d](https://github.com/nicsuzor/academicOps/commit/078f88d3b3cb8dd5926acb698d176380fe451423))
- remove test_sixteen_simultaneous_evaluations_are_all_answered_in_parallel ([64d32db](https://github.com/nicsuzor/academicOps/commit/64d32db04fa1cf0645b46e880d8604728a2a2dd5))

### Miscellaneous

- delete 20 dead files across specs, plugins, lib, and tests ([0b0e090](https://github.com/nicsuzor/academicOps/commit/0b0e090cab93f44411db0ed34a12bed676be029b))
- delete plugins.disabled dead halves, dead PKB hook, and unship plugin tests ([4ca54c2](https://github.com/nicsuzor/academicOps/commit/4ca54c2375ed22c5d11e80749a96000555bc937e))
- make pytest output more concise ([4133ea5](https://github.com/nicsuzor/academicOps/commit/4133ea570195d0e57aee166b53632f0b180f1595))
- **tests:** remove dead demo marker and addopts filter ([00ee458](https://github.com/nicsuzor/academicOps/commit/00ee458a8b5f5d5ee1cf1970aecda47b85ed61b8))
- **tests:** remove dead demo marker and addopts filter ([6fc9306](https://github.com/nicsuzor/academicOps/commit/6fc9306a7d1212aec405d6d40e287e54ff7638de))

## [0.9.0](https://github.com/nicsuzor/academicOps/compare/v0.8.1...v0.9.0) (2026-08-27)

### Features

- **pkb:** sharpen Discord executive briefing standard and ADHD accommodations ([6187d9d](https://github.com/nicsuzor/academicOps/commit/6187d9d55dde7c4485ff83f2a3020e427b61dd36))
- **pkb:** sharpen Discord executive briefing standard and ADHD accommodations ([034ecd2](https://github.com/nicsuzor/academicOps/commit/034ecd26c3f6d8410a13b4b46a645b9f8b2e29f2))

### Bug Fixes

- **pkb:** reconcile must record merged PRs as settled and never re-open human decisions ([1bc49a9](https://github.com/nicsuzor/academicOps/commit/1bc49a9a3ce9ce0e6286627bbfc8cda2a5446ec9))
- **pkb:** reconcile must record merged PRs as settled and never re-open human decisions ([5ba0c8d](https://github.com/nicsuzor/academicOps/commit/5ba0c8d7316d7db62a2269f9d7d809ea601e7ce3))
- **pkb:** remove pkb_context references from q and brief skills ([ebbb9fc](https://github.com/nicsuzor/academicOps/commit/ebbb9fc51e82e773d1d3546eccf22e7def73b802))
- **pkb:** remove pkb_context references from q and brief skills ([e443f64](https://github.com/nicsuzor/academicOps/commit/e443f642e9d10f54f699dac4b8263824bf24823f))

### Documentation

- **core:** remove container field-test requirement from CORE.md ([24f6e6a](https://github.com/nicsuzor/academicOps/commit/24f6e6ac3ac303f613893605f9e7a928c3d71ca6))

### Miscellaneous

- pin next release to 0.9.0 ([143bc24](https://github.com/nicsuzor/academicOps/commit/143bc24e23c0175a82a8be6602ceadce2430e839))

## [0.8.1](https://github.com/nicsuzor/academicOps/compare/v0.8.0...v0.8.1) (2026-08-22)

### Features

- **epistemics:** enforce subagent return contract and basis-gated negative claims ([42f6a06](https://github.com/nicsuzor/academicOps/commit/42f6a062514304c3c20038ad54455c77c4a3aca5))
- **epistemics:** enforce subagent return contract and basis-gated negative claims ([6e7a9e6](https://github.com/nicsuzor/academicOps/commit/6e7a9e6058a49c7129765f912db435b8a9cc290f))
- **pkb:** add immediate PKB task update obligation to email workflows ([2fab33d](https://github.com/nicsuzor/academicOps/commit/2fab33d33df135d4cd2d7739fe57d7d6fe87b815))
- **pkb:** add immediate PKB task update obligation to email workflows ([3439d31](https://github.com/nicsuzor/academicOps/commit/3439d315bd2c77ce9b84a3c89249917a7d0b6d70))

### Documentation

- **ida:** add subagent return channel rule to dispatch workflow ([a25692b](https://github.com/nicsuzor/academicOps/commit/a25692bcb6e63d955db0ef2b52768dc7ae5ac037))
- **ida:** add subagent return channel rule to dispatch workflow ([bccd1cd](https://github.com/nicsuzor/academicOps/commit/bccd1cdbaf5eeaa5fbf3bdfb46d7ced62a5ac241))

## [0.8.0](https://github.com/nicsuzor/academicOps/compare/v0.7.3...v0.8.0) (2026-08-21)

### Features

- **ida:** document SSH dispatch path for pc, host from POLECAT_HOST ([129f987](https://github.com/nicsuzor/academicOps/commit/129f98794621e54faf9cbe7bbdc75098235434fd))
- **orchestrate:** add session-trace skill for Phoenix span export ([3862271](https://github.com/nicsuzor/academicOps/commit/38622714a4e0ca96a9d4f9815cbfc7fd5cc45352))
- **orchestrate:** session-trace skill -- export a session's Phoenix spans as trees, controller view, and contamination report ([e5b160f](https://github.com/nicsuzor/academicOps/commit/e5b160f0a2ee0bc0d0441f0d1741ad8a1384e270))
- **pkb,orchestrate:** routine capture floor, pipeline re-cut, academic paper spine, pc timeout convention ([b6b2b33](https://github.com/nicsuzor/academicOps/commit/b6b2b3328f93e6e6fa21abeacb234e42c792edc7))
- **polecat:** add dynamic host port mapping (-P/--port) for container port 8080 ([5855111](https://github.com/nicsuzor/academicOps/commit/5855111823715ac12ddec80d0e67b8ba1e5f7565))
- **polecat:** expose container port 8080 and publish dynamic host port by default ([a7130fc](https://github.com/nicsuzor/academicOps/commit/a7130fc45d30818ca86b5ce26c4daf818f513f79))
- **polecat:** forward GENAI_ENGINE_TRACE_ENDPOINT and protocol from env, set task identifier ([f9e3941](https://github.com/nicsuzor/academicOps/commit/f9e39418b7f7ced64fd2a39fafba92421d7d4f0b))
- **polecat:** read configs in a DRY way from polecat.yaml with no env var fallback ([b78be37](https://github.com/nicsuzor/academicOps/commit/b78be3785a8576f9000495881775c255357037d1))
- **polecat:** resolve source branch from --branch, fallback to origin refs, and speed up clones with --no-checkout ([c45c28f](https://github.com/nicsuzor/academicOps/commit/c45c28f528d4bbcd46a0b0bb2d6551fa97a91042))
- **pre-commit:** reinstall H39 horizontal rule prohibition and R5.6 orphan md gate ([a2b5d20](https://github.com/nicsuzor/academicOps/commit/a2b5d20efd10eeb3743369dcb80d72cba6bbd13a))
- **telemetry:** leverage Phoenix MCP in debug skill and enforce trace endpoint in entrypoint ([b1119a3](https://github.com/nicsuzor/academicOps/commit/b1119a39841a7985ef9f8c65807185e2540e07ff))
- **transcripts:** replace legacy transcript pipeline with Phoenix OTel trace renderer ([4f9db74](https://github.com/nicsuzor/academicOps/commit/4f9db749d6f90b7f7c13d531fc97977e5ab150cb))
- **transcripts:** replace legacy transcript pipeline with Phoenix OTel trace renderer ([987f863](https://github.com/nicsuzor/academicOps/commit/987f863dee643742ed815a6ce975020258e7609c))

### Bug Fixes

- address review comments on PR [#2469](https://github.com/nicsuzor/academicOps/issues/2469) and resolve broken doc reference ([c4d4cec](https://github.com/nicsuzor/academicOps/commit/c4d4cec333cfa495faf03f507157bad93b3c61de))
- **build/agy:** omit tools frontmatter when no tools are specified ([403c97a](https://github.com/nicsuzor/academicOps/commit/403c97a9911b485a0065ad1683b91f64df0a7b29))
- **build/agy:** restore explicit tools vocabulary emission for agy agents ([c9b2d10](https://github.com/nicsuzor/academicOps/commit/c9b2d10d83dc3f394139e1e0d5d58d8e5054e755))
- **build/agy:** restrict agy accepted tools to registered set in container ([76c0af7](https://github.com/nicsuzor/academicOps/commit/76c0af74b8af8a5b8e5d79038fb74aee2991a7f9))
- **ida:** give §2 an arrival-time contract -- state + action, not prohibition ([a8a0bcb](https://github.com/nicsuzor/academicOps/commit/a8a0bcb8262d600cd436fd054f8a695db629bc19))
- **ida:** give §2 an arrival-time contract -- state + action, not prohibition ([4ae7f3c](https://github.com/nicsuzor/academicOps/commit/4ae7f3c139c87262d6da3a3ecd3edf1927b90e60))
- **ida:** ssh -t must precede the destination in pc's attach command ([fde691d](https://github.com/nicsuzor/academicOps/commit/fde691d122dafe0820fce9cb1a59fa9f383baa64))
- **orchestrate:** delete dead otel_tracer_core.py ([43ab64b](https://github.com/nicsuzor/academicOps/commit/43ab64b078ad73011f290c10519d2e07fc705982))
- **orchestrate:** fail-fast session.id, share root id with subagents, drop dead trace-inheritance machinery ([cde7211](https://github.com/nicsuzor/academicOps/commit/cde7211d2ffad8d3892bda573e61e46d42ec2837))
- **orchestrate:** guard agy_stop to the genuine end-of-turn payload ([9e5684c](https://github.com/nicsuzor/academicOps/commit/9e5684c49b1beefbf4dba0b2ca4abadfe7176a48))
- **orchestrate:** make OTel tracer hooks harness-agnostic, fix agy_tracer.discover_config ([c7f564a](https://github.com/nicsuzor/academicOps/commit/c7f564a64add8ff59b1133302eb14d67b2f9424c))
- **orchestrate:** remap agy PostInvocation to no-op, fix agy span parentage/kinds ([88564db](https://github.com/nicsuzor/academicOps/commit/88564dbcd9ce7cf6db1bb7e6bf74bfd234b14678))
- **polecat/permissions:** grant unrestricted permissions and fix session_start handler ([6e4ef8a](https://github.com/nicsuzor/academicOps/commit/6e4ef8aa247a05c7151380a7e7621be045b3aed4))
- **polecat:** widen mapping annotation in _resolve_section_env to Mapping ([8787ab3](https://github.com/nicsuzor/academicOps/commit/8787ab31c511cdf722dcd790551f00eb88f3f2ba))
- **polecat:** widen mapping annotation in _resolve_section_env to Mapping ([538c5c6](https://github.com/nicsuzor/academicOps/commit/538c5c63dd37df463c6b0f6958b8f2f3202f8a79))
- **refs:** repoint stale plugins/rbg/pyproject.toml references ([f973352](https://github.com/nicsuzor/academicOps/commit/f9733529f0cd3c28ea224fc3bde155f8ad989c2a))
- **transcripts:** address PR [#2470](https://github.com/nicsuzor/academicOps/issues/2470) review comments on trace markdown and CLI modes ([a8083df](https://github.com/nicsuzor/academicOps/commit/a8083df757bfd88ce446866451672215727d228d))
- untrack otel.txt, patch.diff, tests/test_cope.py.orig ([ff911a6](https://github.com/nicsuzor/academicOps/commit/ff911a69066c11183e092f5a20e9ba676b710316))

### Documentation

- **debug skill:** add subagent lifecycle correlation recipes to Phoenix forensics ([035dcb7](https://github.com/nicsuzor/academicOps/commit/035dcb79781e28ec951b4bed6c26d3e0eca2ed7d))
- **debug:** record agy tool-vocabulary contract, fix MCP scoring, add live-fix-loop ([bb905fb](https://github.com/nicsuzor/academicOps/commit/bb905fb8aa7318b46ae68627aec2bfc240be287d))
- **pkb:** mark daily-skill spec as superseded by the PKB daily-note template ([23278b0](https://github.com/nicsuzor/academicOps/commit/23278b02650dc76c8adf291ec1cdbe9115d5b26e))
- **session-trace:** update skill instructions to search sessions by short slug ([6731095](https://github.com/nicsuzor/academicOps/commit/6731095e182aa384b48cf61822ece8ca22b27565))
- **specs:** pc's recorded grants now include ssh ([570506a](https://github.com/nicsuzor/academicOps/commit/570506a2c9333633921f6a8507eaef9666785b24))

### Miscellaneous

- **dev:** release 0.7.3 ([c302af8](https://github.com/nicsuzor/academicOps/commit/c302af8f8e8e0d69d7787a8d361145d87a2baaa3))
- pin next release to 0.8.0 ([69a8d63](https://github.com/nicsuzor/academicOps/commit/69a8d6385a08200e0cc49de05e4f43d9652593c5))

## [0.7.3](https://github.com/nicsuzor/academicOps/compare/v0.7.2...v0.7.3) (2026-08-16)

### Features

- agent build variants, polecat runner options, transcript caching, orchestration hooks & skills ([7e33d95](https://github.com/nicsuzor/academicOps/commit/7e33d95490818c4ac31dc460899d74c2cf248551))
- **build:** resolve per-client agent variants, and let agy frontmatter be native ([4f1125c](https://github.com/nicsuzor/academicOps/commit/4f1125c91ccf5058e4fe4f9fdc4398dd16af1e3e))
- **ida:** re-enable agy.md agent with conditional sandbox rule ([2b2af3a](https://github.com/nicsuzor/academicOps/commit/2b2af3a288081ae4ecd3e331c4e36973e52f7be5))
- **ida:** render the completion line into the daily note, and stop announcing the gate ([201c21f](https://github.com/nicsuzor/academicOps/commit/201c21fa7187aeca29152c5f7c8933452d17b8d6))
- **ida:** the completion line -- render it from the graph, and stop announcing the gate ([3195dba](https://github.com/nicsuzor/academicOps/commit/3195dba4eab813c8aab9867bac7c99829b6a29f6))
- **orchestrate,pkb:** refine james instructions, enable hearsay batch hook, and format pull skill headers ([bd58f6d](https://github.com/nicsuzor/academicOps/commit/bd58f6d71fd1460cb6843ac04caf1aee251c0cc1))
- **orchestrate:** add session id, datetime+tz, host, cwd to SessionStart hook ([aea98c1](https://github.com/nicsuzor/academicOps/commit/aea98c19a53c884465b5eff153393a8ddc0fc82d))
- **orchestrate:** add session id, datetime+tz, host, cwd to SessionStart hook ([952990a](https://github.com/nicsuzor/academicOps/commit/952990a2af71e031f91cb669bdbcc3d69b0d16b2))
- **orchestrate:** split james into per-client files, both team-oriented ([36a940d](https://github.com/nicsuzor/academicOps/commit/36a940d4c085feb69d200d7be832be19b9cde3a8))
- **polecat,orchestrate:** default agent james, --no-agent flag, james rewrite with client-conditional sections and pkb mcpServers ([a0c3176](https://github.com/nicsuzor/academicOps/commit/a0c3176f3b5148f1a2d40642829f08d75086aa96))
- **polecat:** reintegrate sessions mount and --branch override capabilities ([1ba6888](https://github.com/nicsuzor/academicOps/commit/1ba68885a319a719370809dfa649509fdb61beac))
- **polecat:** reintegrate sessions mount and --branch override capabilities ([abbf5f8](https://github.com/nicsuzor/academicOps/commit/abbf5f8905d4c0c3c2d4cf7c62ca8c8fa19edd63))
- **polecat:** remove default agent; only pass --agent when specified ([3dac085](https://github.com/nicsuzor/academicOps/commit/3dac085f24533db5b8061b4d88632357d6f2458e))
- **polecat:** set CLAUDE_CODE_ENABLE_TODO_TOOLS=1 in containers ([2ec494d](https://github.com/nicsuzor/academicOps/commit/2ec494da4187e1465aea5cfc8394d5d3abb05bb9))
- **polecat:** set CLAUDE_CODE_ENABLE_TODO_TOOLS=1 in containers ([30f7219](https://github.com/nicsuzor/academicOps/commit/30f7219da8b0ded87baf51bf2174a8caac113cd8))
- **polecat:** support --output-format and --prompt options with clean stdout ([f98e31f](https://github.com/nicsuzor/academicOps/commit/f98e31fc51b1178e095110deff8c85aa71ca3040))

### Bug Fixes

- **agents,specs:** standardize agent frontmatter, reconcile authority spec, and cleanup docs ([5682508](https://github.com/nicsuzor/academicOps/commit/5682508d768ff45c7e87709ef6ba9c7edac799f7))
- **agents,specs:** standardize agent frontmatter, reconcile authority spec, and cleanup docs ([4951ada](https://github.com/nicsuzor/academicOps/commit/4951ada68dd8c6f815c02f8e352bf5c105f991a9))
- **agents:** dispatch agy by redirect, never through a pipe ([12800a3](https://github.com/nicsuzor/academicOps/commit/12800a377f4236fa7b8bae3918c0dca42fe0b9e2))
- **agents:** restore allowedTools, disallowedTools, and permissionMode in agent frontmatter ([88e8069](https://github.com/nicsuzor/academicOps/commit/88e80696381b03f35c394ce0eb53c4cf6e22b71d))
- **build/agy:** restore full tool vocabulary fallback for agents omitting tools: ([250921f](https://github.com/nicsuzor/academicOps/commit/250921f8db5ab9d70c38c335207276d26d9a3c4d))
- **build:** add ListAgents to the tool_map vocabulary ([42bdb80](https://github.com/nicsuzor/academicOps/commit/42bdb80c9bc72bb7f670ed8f1ce3d9cce81c8ec2))
- **build:** add ListAgents to the tool_map vocabulary ([2e67764](https://github.com/nicsuzor/academicOps/commit/2e67764bc723b4add2a4d98f6e867483b009266d))
- **build:** omit mcpServers string list in agy agent frontmatter ([9edb529](https://github.com/nicsuzor/academicOps/commit/9edb52973f802a46dc38ec090054199c3b92e046))
- **build:** omit mcpServers string list in agy agent frontmatter ([f7f5335](https://github.com/nicsuzor/academicOps/commit/f7f53355d72ba2818caec4a23369e9eb7ea2734b))
- **hooks,spec:** reconcile canonical hook events, honesty on SubagentStart, and debug skill agy MCP status ([1e0153a](https://github.com/nicsuzor/academicOps/commit/1e0153aca9502e56b3b162bfacba1d2324b34c8a))
- **orchestrate:** fix pc.md citation in plugin.toml and expand allowedTools in pc.md ([5990337](https://github.com/nicsuzor/academicOps/commit/5990337e21884b249830e1911814eeba0b35360a))
- **pc:** add pc to bashScopes to match allowedTools Bash(pc *) ([cf93b77](https://github.com/nicsuzor/academicOps/commit/cf93b772cd2afd5b60b4c7fcc5a3c887ebeda518))
- **polecat:** keep credential values off the docker command line ([cce3c16](https://github.com/nicsuzor/academicOps/commit/cce3c1613f4ba165f7d0291c17477c545f34868e))
- **polecat:** keep credential values off the docker command line ([84d1b76](https://github.com/nicsuzor/academicOps/commit/84d1b76da862a1bf909630715b227443652d83ea))
- **polecat:** output full inner_cmd without truncation on Running stderr message ([334f6a5](https://github.com/nicsuzor/academicOps/commit/334f6a5d7440452ac896d5698b77e6bc6fb857c8))
- **polecat:** stop the new tests leaking real credentials, require run_env ([caaf8f9](https://github.com/nicsuzor/academicOps/commit/caaf8f948792c0bc7aee21359d686874314c1f71))
- repair the 12 failing tests and the type-check gate ([4e482cb](https://github.com/nicsuzor/academicOps/commit/4e482cb98717a8623debc62926201d1480a50833))
- stop-gate blocks again (drop async on rbg stop hooks); preserve workspace on failed dispatch ([542e519](https://github.com/nicsuzor/academicOps/commit/542e519fb5af0d1942ce1f0fb757872c077c2c54))

### Code Refactoring

- **build:** expect &lt;name&gt;.&lt;client&gt;.md instead of &lt;name&gt;.md.&lt;client&gt; ([75bc6ed](https://github.com/nicsuzor/academicOps/commit/75bc6edb62648609e3cad83b2be171d0169c44f5))
- **polecat:** consolidate claude and agy container default configurations ([6d53df2](https://github.com/nicsuzor/academicOps/commit/6d53df2a8b9e2e4e48aff639aaa3caa0fd03aa39))
- **polecat:** remove env var fallback for branch override in favor of strict CLI option ([ab15746](https://github.com/nicsuzor/academicOps/commit/ab15746b1fc22428dabde07ee53fd709deeaad47))

### Documentation

- **core:** require a live-client field test, owned by marsha, for every plugin change ([1e6af5c](https://github.com/nicsuzor/academicOps/commit/1e6af5c8f14db31e966fa993d3628be429424ba9))
- **enforcement:** clarify blocking hooks policy across Claude Code and agy ([b93b134](https://github.com/nicsuzor/academicOps/commit/b93b13460d38f2fa60071a7f9236a04000ab1f71))
- **ida:** extend hearsay rule to require observed/inferred labelling ([f44bbcd](https://github.com/nicsuzor/academicOps/commit/f44bbcd178f2435b377111a79e441f58b333ba94))
- **ida:** extend hearsay rule to require observed/inferred labelling ([a94949f](https://github.com/nicsuzor/academicOps/commit/a94949f61b5760f7c9d58e0cc155eb807754d100))
- **james:** make agent naming an obligation, not advice ([65ddb54](https://github.com/nicsuzor/academicOps/commit/65ddb542fcaae02711bc252408c2b8a52414ab21))
- **james:** make agent naming an obligation, not advice ([d2c44af](https://github.com/nicsuzor/academicOps/commit/d2c44af9cf1c4c409350e534e52382a836ecd870))
- **peer-review:** framing pass, no pre-committed results, scribe length budget ([3c6d22f](https://github.com/nicsuzor/academicOps/commit/3c6d22f5520da9645aa092635d9ff72eab6209fa))
- **specs/future:** orchestrator client-split plan, reconciled review verdict, and teammate-return defect evidence ([70cd597](https://github.com/nicsuzor/academicOps/commit/70cd5975fff8b5fb6ccb7d5cc8f141c08cf2680f))
- **specs:** document allowedTools/hooks/memory/initialPrompt as valid agent frontmatter ([edd6fb2](https://github.com/nicsuzor/academicOps/commit/edd6fb2ea9b353239256079071cff4fa7b49775b))
- **specs:** record q's allowed-tools row in the enforcement register ([7c4009d](https://github.com/nicsuzor/academicOps/commit/7c4009d08abe2b2c932102026b29acac7e643860))
- **triage:** point trend-mode prompt mining at live transcript sidecars ([8ddb364](https://github.com/nicsuzor/academicOps/commit/8ddb36404e33f46e4c537a5c3340fe9fc8f8c19f))

### CI/CD

- run PR Pipeline for pull requests based on agenttools ([2f59208](https://github.com/nicsuzor/academicOps/commit/2f59208a1ac0e0ee40657ef06eaf8072610e6f10))
- run PR Pipeline for pull requests based on agenttools ([56e8b56](https://github.com/nicsuzor/academicOps/commit/56e8b56a0d532753ed6543848cdeaf63a3edde01))

### Build System

- **agy:** translate mcp tools, format mcpServers, strip redundant frontmatter, and output wildcard for absent tools ([d1d9fea](https://github.com/nicsuzor/academicOps/commit/d1d9fea02515f1564e2d8d59f5603bdd2345334e))

## [0.7.2](https://github.com/nicsuzor/academicOps/compare/v0.7.1...v0.7.2) (2026-08-12)

### Features

- **build:** rewrite agy agent tool translation according to verified semantics ([a4e5679](https://github.com/nicsuzor/academicOps/commit/a4e5679c2d8b5fced590384954e8e4764999b835))
- **diagram:** add excal-edit.py arrows check and render --region ([2351fc0](https://github.com/nicsuzor/academicOps/commit/2351fc0e0c414cb0ca10553a2eefb668ed75fe16))
- **diagram:** excal-edit.py arrows check + render --region ([8e639ef](https://github.com/nicsuzor/academicOps/commit/8e639ef0b9c6fe1ac197046f3192dd154898c66c))
- **ida:** fold final-reply standing discipline rules into ida agent definition ([3ae45c9](https://github.com/nicsuzor/academicOps/commit/3ae45c90a4757b8146ef5230060a42ca17129e89))
- **ida:** fold final-reply standing discipline rules into ida agent definition ([5c3b9d7](https://github.com/nicsuzor/academicOps/commit/5c3b9d7a4d7c3af35c4c9eb165433ba2e4bdc4f8))
- **ida:** sharpen ADHD executive briefing standard and hook rules ([b178a6b](https://github.com/nicsuzor/academicOps/commit/b178a6b8414ef2c57517a1d7d9c2da7ec7730b0d))
- **orchestrate:** import Claude Code OTel gRPC tracer into orchestrate plugin ([bc98f41](https://github.com/nicsuzor/academicOps/commit/bc98f4103e11ab655646b7d97a19f12055a7d9f6))
- **orchestrate:** import Claude Code OTel gRPC tracer into orchestrate plugin ([16da41a](https://github.com/nicsuzor/academicOps/commit/16da41a717ee8e79d85a90b33edbf9951ab5fb00))
- **v0.7.2:** OpenInference OTel tracer, AGY tool translation, transcript engine overhaul, and agent discipline ([6170917](https://github.com/nicsuzor/academicOps/commit/6170917179fe933c292c62ee146345669da3548a))

### Bug Fixes

- **build:** let AGY_VERSION/CLAUDE_CODE_VERSION actually refresh their layers; correct MCP registration docstring ([4e56f08](https://github.com/nicsuzor/academicOps/commit/4e56f086dbc79b9df58cf80f891c489aa81f76e3))
- **hooks:** log a warning when claude_code_tracer fails to import ([c595e8e](https://github.com/nicsuzor/academicOps/commit/c595e8ebb53675dc02557a72d989b3db9a98af08))
- **ida:** point quiet.md at the briefing standard instead of restating it ([d001827](https://github.com/nicsuzor/academicOps/commit/d0018278ae3709e9e5e2092d06c4bf4c0de67221))
- **ida:** restore PostToolBatch hook wiring and update assertions ([28d74ba](https://github.com/nicsuzor/academicOps/commit/28d74bab3f23382a8cc23429143744e1574f67ce))
- **orchestrate:** add doc/diagram QA criteria to marsha and strategic-review ([fe364ae](https://github.com/nicsuzor/academicOps/commit/fe364ae39cdebe01652f2aef9811b679a5e7a495))
- **orchestrate:** address strategic review feedback for OTel tracer PR [#2425](https://github.com/nicsuzor/academicOps/issues/2425) ([1a180cc](https://github.com/nicsuzor/academicOps/commit/1a180cc7e85b5953b4d873eaab196c1ddf1e795d))
- **polecat:** do not install ida plugin in polecat containers ([2b6c9ac](https://github.com/nicsuzor/academicOps/commit/2b6c9ac75d2a350fff1950fb0ca936daa62c2dc7))
- **rbg:** unregister hooks again -- agy PostInvocation→Stop fires the rule gate on every tool call ([9e5c62a](https://github.com/nicsuzor/academicOps/commit/9e5c62a16b67a0ab74ba7b177993d7a923b8f01d))
- **tracer:** annotate TracerProvider kwargs dict as dict[str, Any] ([6e8ad0e](https://github.com/nicsuzor/academicOps/commit/6e8ad0e1d8d97e330ebe83175a079fa257c888f2))
- **tracer:** bound OTLP span export with a 2s timeout ([04cfee7](https://github.com/nicsuzor/academicOps/commit/04cfee73b7bd8895bb62a4aefd418a73457fd906))

### Reverts

- **dogfood:** drop the process-scoped hypothesis clause -- blind re-test showed no gap to close ([d5759f0](https://github.com/nicsuzor/academicOps/commit/d5759f0ee55b03288fbf3037b05326407af984a0))

### Documentation

- **build:** label the call_mcp_tool omission as a dated [#2422](https://github.com/nicsuzor/academicOps/issues/2422) mitigation ([a6237f9](https://github.com/nicsuzor/academicOps/commit/a6237f9c21787e1e5de88d92b42885292ddce04c))
- **core:** update agy defect note to MCP issue [#2422](https://github.com/nicsuzor/academicOps/issues/2422) and fix test docstrings ([3158803](https://github.com/nicsuzor/academicOps/commit/3158803caf30acfcab654e3298602645a6b43815))
- **debug:** update agy diagnostic advice for frontmatter tools and retire defect [#2387](https://github.com/nicsuzor/academicOps/issues/2387) reference ([63388f0](https://github.com/nicsuzor/academicOps/commit/63388f0277549ab3f81edc30d46d9e86a81bac95))
- **ida:** correct agy wrapper invocation, MCP and skill forms ([e93b1dc](https://github.com/nicsuzor/academicOps/commit/e93b1dcc6beee250996f72e06443b3a922bbab66))
- **ida:** warn against briefing findings instead of the user's task ([20c7ed9](https://github.com/nicsuzor/academicOps/commit/20c7ed932be294a1cbfe1a6476d0fa3c379d21a6))
- **reconcile:** add concise task status reconciliation instruction ([d89a639](https://github.com/nicsuzor/academicOps/commit/d89a639ae78d09fc86e05e196bd9b68af0f41675))
- **skills:** make hypotheses falsifiable, keep doctrine out of briefs, bar verdicts from absence ([4ca9d2c](https://github.com/nicsuzor/academicOps/commit/4ca9d2cff54c0e231959ee2f0309630153e0fde2))
- **specs:** mark the enforcement carriers this branch deleted ([04b584e](https://github.com/nicsuzor/academicOps/commit/04b584eda6b0cdb8b5acef48b253ee8e8a165f1e))
- **specs:** reconcile ARCHITECTURE with what the branch ships ([829d17f](https://github.com/nicsuzor/academicOps/commit/829d17fec6efb219ad81ec934162689bbe950a36))
- **tracer:** record why transcript discovery cannot reuse lib/py/transcripts ([edacc46](https://github.com/nicsuzor/academicOps/commit/edacc46bd4b3d47c8f093f6c3178bcfdfbb3704a))

### Tests

- **tracer:** assert the export timeout on both exporter constructions ([9eeac2e](https://github.com/nicsuzor/academicOps/commit/9eeac2ef42ea28c85d4f5c6e30e82ee93bb20d83))

## [0.7.1](https://github.com/nicsuzor/academicOps/compare/v0.7.0...v0.7.1) (2026-08-07)

### Features

- Add unified ida-flat orchestrator ([bd74ab6](https://github.com/nicsuzor/academicOps/commit/bd74ab610d0d5b06f24c14695b3786d6501933c7))
- add unified ida-flat orchestrator for testing flat delegation hierarchy ([8b847ba](https://github.com/nicsuzor/academicOps/commit/8b847ba714924545bebbf3d88e340da8cb075644))
- **aops-jr:** restore exit_reflection gate and finalize face plugin extraction ([e9da3fc](https://github.com/nicsuzor/academicOps/commit/e9da3fc3217e23b03b2bbefce7fb40b72d0ae545))
- **diagram:** add prose guidelines, diff mode, resize fit, overlap & render scripts to diagram skill ([6c984ab](https://github.com/nicsuzor/academicOps/commit/6c984abc653968bddafa1d9af2f8262718633d28))
- **diagram:** address library items from the edit scripts ([1b6d4e2](https://github.com/nicsuzor/academicOps/commit/1b6d4e21703e72a96f90b67d2e434e5b1508f257))
- **diagram:** bundle ten planning libraries ([00c9d95](https://github.com/nicsuzor/academicOps/commit/00c9d951f6a0f804d725872f263a0e9c4801ce7b))
- **diagram:** efficient .excalidraw handling, library addressing, and ten planning libraries ([5131281](https://github.com/nicsuzor/academicOps/commit/51312812a69469a15a42c3e3a2831bc9dcfd8b09))
- **diagram:** read/edit protocol + canned viewer for large .excalidraw files ([918877f](https://github.com/nicsuzor/academicOps/commit/918877f41be3598a2ab0bfb6b6bd25f0af5780f3))
- **enforcement:** take the rule roster and permission surface dark ([9f4644e](https://github.com/nicsuzor/academicOps/commit/9f4644eeca3c70ac58f2c1df5d41b01078ae9bcf))
- **hooks:** consolidate Stop-time reminders into the exit_reflection gate ([3a1efa5](https://github.com/nicsuzor/academicOps/commit/3a1efa51d45c2dc464bf3811aa3f89faf7762ba2))
- **hooks:** consolidate Stop-time reminders into the exit_reflection gate ([622cb11](https://github.com/nicsuzor/academicOps/commit/622cb1198411bf79b74e3372f67ff0e7a635bf7d))
- **hooks:** suppress verify-reminder PostToolUse hook for background Agent launches ([430e3b9](https://github.com/nicsuzor/academicOps/commit/430e3b9ca03e10ebc20d0507303a1624448d5325))
- **hooks:** suppress verify-reminder PostToolUse hook for background Agent launches ([#2323](https://github.com/nicsuzor/academicOps/issues/2323)) ([06d3f9c](https://github.com/nicsuzor/academicOps/commit/06d3f9c334001c1068f443a7dfb7505ba52e4b5f))
- **packaging:** package aops-pkb as standalone installable plugin ([a0b3d4d](https://github.com/nicsuzor/academicOps/commit/a0b3d4daee0f0a4b5e5a17b9ea6857421f8d0d4f))
- **pkb:** ship the task pipeline -- capture, situate, brief, reconcile ([18eb80b](https://github.com/nicsuzor/academicOps/commit/18eb80b4afb71c265451141ec856d3a4c98cef80))
- **polecat:** persist run record exit code, commits, image digest, container id, seeded prompt to run.json ([b6f391c](https://github.com/nicsuzor/academicOps/commit/b6f391c53cacc276853082d5e903437fa5d95e21))
- **polecat:** relocate polecat dispatch into core + rescope aops-jr ([abef6b4](https://github.com/nicsuzor/academicOps/commit/abef6b4a39fe1d3bc25920d194fd87d89d23b9c6))
- **polecat:** relocate polecat dispatch into core + rescope aops-jr ([e2ec427](https://github.com/nicsuzor/academicOps/commit/e2ec427314e15c534c06894396b004244490eb4c))
- **polecat:** require git identity in polecat.yaml with no host env fallback ([15f1bdc](https://github.com/nicsuzor/academicOps/commit/15f1bdcc5b3ca2e4d1df6d9bafd383d41a9cdd41))
- **polecat:** resolve isolated workspace HEAD and origin from canonical_dir ([a5a02c6](https://github.com/nicsuzor/academicOps/commit/a5a02c6f40e4d9f5d23a9df8a0568c7e913919ae))
- **polecat:** set push.autoSetupRemote=true on local clone ([c7dceb9](https://github.com/nicsuzor/academicOps/commit/c7dceb9cfe05309ea35d51c068dea2bdd1ed1d8c))
- **pr-reviewer:** add enforcement-change doc-currency check ([749a2ee](https://github.com/nicsuzor/academicOps/commit/749a2ee5e30d34488dbf033bcfc4edfb94ec7978))
- **pr-reviewer:** add enforcement-change doc-currency check ([8cb7d57](https://github.com/nicsuzor/academicOps/commit/8cb7d5753bd0d0e27c62a6b2007285630691669e))
- transcript discovery, launcher sanitization, OTEL telemetry, and 4-tier renderer hardening ([9ebb6d8](https://github.com/nicsuzor/academicOps/commit/9ebb6d872224bcc89444264d3b1cdbb57f580175))
- **transcripts:** differentiate human prompts from hook-injected context ([204f6fb](https://github.com/nicsuzor/academicOps/commit/204f6fb43fd500ba645f07246db7228e4648ae7c))
- **transcripts:** discover polecat sessions under $AOPS_SESSIONS/logs/ ([8b491e1](https://github.com/nicsuzor/academicOps/commit/8b491e16b082b3cfea382102c5c8442501dd9260))
- **v0.5:** install ergonomics for aops-jr and reflexes-cope optional plugins ([1de9abd](https://github.com/nicsuzor/academicOps/commit/1de9abd2526ac003be643b1bcd7e093524c00595))
- **v0.5:** redirect PR [#2306](https://github.com/nicsuzor/academicOps/issues/2306) to reflexes-cope plugin and strip core quality gates ([af17e3b](https://github.com/nicsuzor/academicOps/commit/af17e3bf14f29a973802d131ace3cbd4f3fbd870))
- **v0.5:** redirect PR [#2306](https://github.com/nicsuzor/academicOps/issues/2306) to reflexes-cope plugin and strip core quality gates ([a9e7e13](https://github.com/nicsuzor/academicOps/commit/a9e7e1350d2ad72d3e0bd8dd717d00ec9952f5a6))

### Bug Fixes

- address Copilot review comments on ida-flat PR ([9bcc99f](https://github.com/nicsuzor/academicOps/commit/9bcc99f49ce26ba7adef2fdfe489f70125728496))
- **agents:** break agent/skill fork cycles and repair the hearsay handler ([b2de4b1](https://github.com/nicsuzor/academicOps/commit/b2de4b1f59511faf70f392567b9506b7832038c4))
- **aops-jr:** configure hatchling build to allow empty package list ([#2324](https://github.com/nicsuzor/academicOps/issues/2324)) ([a7923ba](https://github.com/nicsuzor/academicOps/commit/a7923ba5bd8aced91ba2dc2fa74794104a6d6e11))
- **aops-jr:** stop building aops-jr as a wheel -- package = false ([2849438](https://github.com/nicsuzor/academicOps/commit/2849438efc026968c9fa60b792218d245f67dc36))
- **aops-jr:** stop building aops-jr as a wheel -- package = false ([d9e46c0](https://github.com/nicsuzor/academicOps/commit/d9e46c05b6ad66b3e3dc2e33d04efda6db39f92d))
- **brief:** resolve the index-drift conflict and give brief a raw-note path ([12acf86](https://github.com/nicsuzor/academicOps/commit/12acf867a97b8eb18536f8da475f19fee514385d))
- **build:** clean install-dev agy plugin handling and repoint specs to orchestrate ([01a9fca](https://github.com/nicsuzor/academicOps/commit/01a9fca7f739806db4572549df12a147a71a1b84))
- **build:** clean install-dev agy plugin handling and repoint specs to orchestrate ([80baa8b](https://github.com/nicsuzor/academicOps/commit/80baa8b168745c0c1e56fbe44f4f1e43b8daff06))
- **build:** dedupe orchestrate entry in marketplace.toml from merge ([e272642](https://github.com/nicsuzor/academicOps/commit/e27264267c3aadb60258842fe5c9977639eb6dae))
- **build:** wire orchestrate into the build, fix agy hook regression, address review ([a262cf6](https://github.com/nicsuzor/academicOps/commit/a262cf611006f1495d3bfbbd4aa2355af0c4dd7c))
- **build:** wire the PKB MCP server for agy via the resolvable placeholder ([fefcb21](https://github.com/nicsuzor/academicOps/commit/fefcb21b4eaa55fea8ed17374fda976b9de407b7))
- **cloud-setup:** retry tailscale install, correct plugin install list ([463beee](https://github.com/nicsuzor/academicOps/commit/463beee523f5823c1ef414141706cd100b1eb47b))
- correct PKB tool-permission name in james and rbg ([28b4103](https://github.com/nicsuzor/academicOps/commit/28b41031fe4251ee188d3d60f761b4a75f068a60))
- **cron:** pin repo-sync fetch to origin and force HTTPS for all git subprocesses ([90d2721](https://github.com/nicsuzor/academicOps/commit/90d2721128e04925f68e06d4b80151aa5868efb7))
- **cron:** pin repo-sync fetch to origin and force HTTPS for all git subprocesses ([bd9a3d7](https://github.com/nicsuzor/academicOps/commit/bd9a3d70ed9e0bad37c0787e85212fc08f4b2b33))
- **dogfood:** restore force of named-surface invariant ([48fbbff](https://github.com/nicsuzor/academicOps/commit/48fbbffd0ee337351c2a0b896978e0ef148da475))
- **gates:** canonicalize gate_dispatch.py into aops/hooks/, remove plugin duplicates ([e25759f](https://github.com/nicsuzor/academicOps/commit/e25759fecc8e076a1eba1d3b840dc266cd8e6da6))
- **gates:** remove reflexes-cope's hand-maintained gate primitives, use canonical fan-out ([6b70ee5](https://github.com/nicsuzor/academicOps/commit/6b70ee555f5a79894fcf8e7c4a2f02e3249c1714))
- **harness:** headless non-interactive fail-fast + PEP420 hooks namespace -- recovered from undelivered worker run ([72781ce](https://github.com/nicsuzor/academicOps/commit/72781cee9d30ec47dcb9fe4db6918699516594e0))
- **hooks:** drop the cross-plugin read of rbg's OTel module ([065997f](https://github.com/nicsuzor/academicOps/commit/065997fab8b2b4379693226e77092951f45cc9b3)), closes [#2373](https://github.com/nicsuzor/academicOps/issues/2373)
- **hooks:** restore the Stop registrations and rbg's ruleset advisory ([fd346e4](https://github.com/nicsuzor/academicOps/commit/fd346e4b3c1cfe190c3d144697dd1f8eda34f530))
- **hooks:** use datetime.UTC alias in the hook-fire log timestamp ([f6c3de9](https://github.com/nicsuzor/academicOps/commit/f6c3de9c206893bd0416e97cfa664f5301396b10))
- **hooks:** write polecat-session-hooks.jsonl on every hook fire ([e19c252](https://github.com/nicsuzor/academicOps/commit/e19c2523a5e9dd50f98804c2412e0067b85da8bd))
- **lint:** widen refcheck to root-level docs; fix stale copilot-instructions claims ([9f6f840](https://github.com/nicsuzor/academicOps/commit/9f6f840355fbb43f0515f624503d921c4f79ef9d))
- make the credential-isolation message truthful ([73529b0](https://github.com/nicsuzor/academicOps/commit/73529b0ee77aaa5e86a8a526a31a223530151a28))
- narrow sessionId so basedpyright accepts it, and run it in make lint ([f9ef1c8](https://github.com/nicsuzor/academicOps/commit/f9ef1c88f3e53dd242203d4a7af1c4adb6fe667f))
- **pkb:** /q places captured work properly; drop carried-forward scars ([20514f8](https://github.com/nicsuzor/academicOps/commit/20514f84d5281eb0421b4eddcdd8daff0f28451a))
- **pkb:** cut on who does the work, not on whether it blocks ([5b11d74](https://github.com/nicsuzor/academicOps/commit/5b11d741c24d506c323ff8d8e333ba42cd89dc40))
- **polecat:** a loopback service URL was unreachable from every container ([325c7e6](https://github.com/nicsuzor/academicOps/commit/325c7e63271dd416ab0d18c9efda82e7620f717c))
- **polecat:** add harness delivery guard against uncommitted changes and unpushed commits ([684ecb7](https://github.com/nicsuzor/academicOps/commit/684ecb78b4f9b1d1fc471bb9268b742045d79532))
- **polecat:** interpolate resolved polecat_home in workspace error ([a2f238b](https://github.com/nicsuzor/academicOps/commit/a2f238b2b58a31cea0174940b009222badea5ddc))
- **polecat:** interpolate resolved polecat_home in workspace error ([64dc3b0](https://github.com/nicsuzor/academicOps/commit/64dc3b041b44e891b7bbf667de643d8dac39063c))
- **polecat:** isolate worker workspace via per-session git worktree ([ac8a6bb](https://github.com/nicsuzor/academicOps/commit/ac8a6bb29d0aa412a699da9b0c86d2959d8cfcf4))
- **polecat:** isolate workspaces via standalone clone, not linked worktree ([eb39a0e](https://github.com/nicsuzor/academicOps/commit/eb39a0ee0f7a7015b0864028b1a176bb03e9f44f))
- **polecat:** supply git_identity in test mocks and type annotations ([213ba83](https://github.com/nicsuzor/academicOps/commit/213ba83d88e34d83b5ce1e9dd82451e1a7dc1239))
- **provenance:** widen _load_json's catch so a bad registry can't drop the handler ([e6e124a](https://github.com/nicsuzor/academicOps/commit/e6e124aadfe6def84bc5b76555b9ebee471d4b98))
- reconstruct whole sessions, and let an empty session come back ([97138d6](https://github.com/nicsuzor/academicOps/commit/97138d6cf6d7c57483330f5e3e3b04fb3b2178b2))
- redact the sidecar's values, not its serialised text ([0f0e4bb](https://github.com/nicsuzor/academicOps/commit/0f0e4bba51b956400a01ba9ebae9f63f45b66453))
- repair live v0.6 defects found by self-test diagnosis and PR review ([b7eb711](https://github.com/nicsuzor/academicOps/commit/b7eb71153adc6e7c5fd3cf386d6ed8e15cf6258f))
- satisfy ruff import ordering in orchestrate hooks ([dc916a2](https://github.com/nicsuzor/academicOps/commit/dc916a24abbfd13cc75b02aff322e488787025e2))
- **telemetry:** stop reporting against a denominator a hook can't observe ([c925263](https://github.com/nicsuzor/academicOps/commit/c9252639277985b2f4d5106e952a611760d7a6a4))
- **tests:** update aops-jr/polecat -&gt; aops/polecat import paths post-relocation ([65b1f96](https://github.com/nicsuzor/academicOps/commit/65b1f96e59dd956478fc1540f530d109c5f01d01))
- **transcripts:** bound the push in a retry loop against the cross-host race ([1b626ac](https://github.com/nicsuzor/academicOps/commit/1b626ac4375d82edae79ad836ae9ae5b6ffabbdc))
- **transcripts:** corrected token and cost accounting ([6332bed](https://github.com/nicsuzor/academicOps/commit/6332bed7b9ce7c126a4ede158647674f890e6080))
- **transcripts:** pull before pushing the sessions repo ([7787f5d](https://github.com/nicsuzor/academicOps/commit/7787f5da42f565263084f2a0f7a2bcb954de504f))
- **transcripts:** pull before pushing the sessions repo (non-fast-forward push silently drops transcripts) ([6bdaf28](https://github.com/nicsuzor/academicOps/commit/6bdaf281a20b624890e12cb1386b82ac865622aa))
- **transcripts:** reinstate secret redaction and fail the aops-ts sync closed ([1e5ef49](https://github.com/nicsuzor/academicOps/commit/1e5ef491b3f32420fdc55cc6351d09f6225062c1))
- **transcripts:** reinstate secret redaction, fail aops-ts sync closed ([48ed4f2](https://github.com/nicsuzor/academicOps/commit/48ed4f26e6de13376774bbafcb95e9138721afae))
- **transcripts:** stop HTML escaping from defeating credential redaction ([#2373](https://github.com/nicsuzor/academicOps/issues/2373) remediation) ([950f432](https://github.com/nicsuzor/academicOps/commit/950f432b0d79e732c9d235bc64e9977a76a9392a))
- **transcripts:** stop HTML-escaping from defeating credential redaction ([3788cd1](https://github.com/nicsuzor/academicOps/commit/3788cd13838f90a74a3886fd5b8e702ab11bcc7a)), closes [#2373](https://github.com/nicsuzor/academicOps/issues/2373)
- **v0.5:** repoint core hooks to shipped files, dedupe PostToolUse, fix topology spec, add INSTALL.md ([82b1b34](https://github.com/nicsuzor/academicOps/commit/82b1b34ad54197d4c3c2913593cf05ba2f6f05c0))
- **workflows:** investigation composed an empty review set and halted brief ([bb23d55](https://github.com/nicsuzor/academicOps/commit/bb23d5520db6bc74dd914628fdbea83fcab59d45))

### Performance Improvements

- **docker:** order polecat image layers by invalidation frequency ([6e13894](https://github.com/nicsuzor/academicOps/commit/6e138940589bb18f85f8554c0a9d0726183f51ca))

### Code Refactoring

- **diagram:** drop the v1 libraries ([b4ccbd8](https://github.com/nicsuzor/academicOps/commit/b4ccbd890d1d74751a829e0db060be9db9886f4c))
- **gates:** establish single canonical source for gate primitives and strip build artifacts from plugins ([6243c4a](https://github.com/nicsuzor/academicOps/commit/6243c4ad52789ef713e8caa466069ab07def199b))
- **ida:** plan becomes strategize and moves to ida ([08215b8](https://github.com/nicsuzor/academicOps/commit/08215b85fc100c907b6094b63d620e8fad6c9d42))
- **instructions:** decouple brief's review gate and dispatch's own rules ([59301f8](https://github.com/nicsuzor/academicOps/commit/59301f831f4a16bc6f8ff5ee4884a136f4b0c373))
- **instructions:** fold situate into brief, cut library cookbooks ([ced61e0](https://github.com/nicsuzor/academicOps/commit/ced61e026b631b719acbca7b1b2c62a108ec276a))
- **instructions:** v0.7 instruction–design alignment audit ([d4aae7f](https://github.com/nicsuzor/academicOps/commit/d4aae7f61c8d6bf4608c3acbd7986adf75826620))
- **instructions:** v0.7 instruction–design alignment audit (−6,908 lines, −38%) ([b60072b](https://github.com/nicsuzor/academicOps/commit/b60072b3754698130b8070da3258f3a314e95cc8))
- Migrate doctrine to axioms and remove includes from agents ([e3b3666](https://github.com/nicsuzor/academicOps/commit/e3b3666241e572261eae50b5aaf28d64c15b848f))
- **pkb:** merge workflow into brief; brief composes and stops ([98359b9](https://github.com/nicsuzor/academicOps/commit/98359b91d05d27c13699f14a1d71539d73e2e0fc))
- **polecat:** drift cleanup -- no dispatch exceptions, no settings-mirror tests ([ad922dc](https://github.com/nicsuzor/academicOps/commit/ad922dc41d673ffaaf651a4d255790cd54614168))
- reorganise into a shared core with six plugins ([32695d9](https://github.com/nicsuzor/academicOps/commit/32695d9eff822ddfa31b04dc20d2ec01e1d0d17d))
- v0.6 reorganise into a shared core with six plugins ([f3f44bf](https://github.com/nicsuzor/academicOps/commit/f3f44bfd0e4b5b97e0c01a47f6d8445bb49b94a5))

### Documentation

- add enforcement register, slim the enforcement spec ([740098d](https://github.com/nicsuzor/academicOps/commit/740098d0a692f1a1bfbbd4edbfcd674ba0360a94))
- **audit:** commit sentinel handoff and multi-agent execution audit records ([4e36e53](https://github.com/nicsuzor/academicOps/commit/4e36e53232ecda2efc20bd40a26d701c73fee36f))
- commit/push discipline + diagram tandem-editing rules ([#2367](https://github.com/nicsuzor/academicOps/issues/2367)) ([866724a](https://github.com/nicsuzor/academicOps/commit/866724a29f0cbe6acd27461bbe66521e6cda271f))
- **core:** require immediate commit+push, forbid backup files ([0afd38e](https://github.com/nicsuzor/academicOps/commit/0afd38e426b95ed2639a6593953764fa839aad18))
- correct transcript converter availability references ([8533888](https://github.com/nicsuzor/academicOps/commit/8533888bd7147803514031b687f316420ad7f753))
- **debug:** document double-dash flag separation and response assertions in debug skill ([f0b2748](https://github.com/nicsuzor/academicOps/commit/f0b2748439e101e8d0f9156636045a81bba8c85a))
- **debug:** require verifying model response string in section 3 ([6277788](https://github.com/nicsuzor/academicOps/commit/627778861fa5b4d810f357fd188efb601a847f5f))
- **diagram:** document the live tandem-editing workflow ([a64a950](https://github.com/nicsuzor/academicOps/commit/a64a9504654e0ea8f146fc5864d9e42c8458adb5))
- **diagram:** forbid narrating change history in diagrams ([1cbbca2](https://github.com/nicsuzor/academicOps/commit/1cbbca2a58ad2d9be1158df146b12058ae4a4173))
- **doctrine:** named-teammate spawns cannot carry a return contract ([2855822](https://github.com/nicsuzor/academicOps/commit/2855822e668d16f576969fedc8f96390f3b6f68d))
- **doctrine:** promote seven ratified junior rules into the plugins ([bb54a7c](https://github.com/nicsuzor/academicOps/commit/bb54a7ccc824f084467981dba3fcb4e03ac34866))
- **dogfood:** add surface invariant to skill ([12a2211](https://github.com/nicsuzor/academicOps/commit/12a22119e1b22a64ef20cafd405399d1c82f3d39))
- **enforcement:** update enforcement.md currency for reflexes-cope advisory evaluator ([dcb29c7](https://github.com/nicsuzor/academicOps/commit/dcb29c71c13b04ec02fde081f67a70171db2d6ed))
- **packaging:** resolve doctrine-source deferral in v0.5 topology spec ([1364edf](https://github.com/nicsuzor/academicOps/commit/1364edff4a72f2508cb99c18e2d2ee25f5a7ce37))
- plugin-rename drift, rbg stop-gate contradiction, dangling refs ([9bc918e](https://github.com/nicsuzor/academicOps/commit/9bc918e4aa89005f9cd16ebac63ae2c9b26431fe))
- **polecat:** document POLECAT_AGENT_HOME in the agy dev-loop ([6463d05](https://github.com/nicsuzor/academicOps/commit/6463d05281bcba51a2715566e6543d38f6e914af))
- **polecat:** document seed-delivery verification guard ([6235dfc](https://github.com/nicsuzor/academicOps/commit/6235dfc140b7b0427abf6ea0edb0f5a8167c07b5))
- **polecat:** document seed-delivery verification guard ([93df470](https://github.com/nicsuzor/academicOps/commit/93df470a528540f7fc33877367841124d0685ba8))
- **polecat:** fix agy transcript path in tmux-interactive-driving spec ([c4788cf](https://github.com/nicsuzor/academicOps/commit/c4788cf9bffd11e338934f8b0444f90ad39cbfd7))
- re-verify the enforcement register against v7.1 ([8f598c7](https://github.com/nicsuzor/academicOps/commit/8f598c7d144d5d51ec53a16e8507285c21e1a10f))
- **readme:** repoint stale aops-jr/polecat + aops-pkb/agents paths to v0.5 layout ([475869e](https://github.com/nicsuzor/academicOps/commit/475869e34a7b48e1004c4d17bd36f411f124f2ba))
- replace dead scripts/format.sh reference with real commands ([abb8839](https://github.com/nicsuzor/academicOps/commit/abb88398b876a4a3973331aa9234b6a59954eb70))
- repoint references left dangling by the lib/doctrine dissolution ([ac08dbe](https://github.com/nicsuzor/academicOps/commit/ac08dbef9b815adbd2842072ff5fd2b3278caeb5))
- repoint references that moved, remove those with no successor ([1142b0a](https://github.com/nicsuzor/academicOps/commit/1142b0ad8c5c37ec2d09c2ef2b3d8ca6ddcb27ae))
- resolve the dangling lesson-routing include and the add-rule dead ends ([180c7a2](https://github.com/nicsuzor/academicOps/commit/180c7a200dfbd68986c78dbb6570f0caf059eb49))
- **skills:** field-test -- end-to-end validation guide as goals and checks ([370e25c](https://github.com/nicsuzor/academicOps/commit/370e25c6f305a5f9b636f6ecd4c7745433e2747d))
- **skills:** field-test §11 -- publish grades on the wired map ([3dffc3c](https://github.com/nicsuzor/academicOps/commit/3dffc3c3e24b3ea4c80c911382840e35bfd3ce77))
- **specs:** add v0.5 modular topology + gate disposition spec ([fb42f21](https://github.com/nicsuzor/academicOps/commit/fb42f21e7d119563ec4d33eda07c3a2773a7b34e))
- **specs:** apply strategic-review findings to v0.5 topology spec ([77cdeeb](https://github.com/nicsuzor/academicOps/commit/77cdeeb20507ad7a28c8478a839a00272f052dc1))
- **specs:** correct stale findings in v0.5 topology spec ([d047c12](https://github.com/nicsuzor/academicOps/commit/d047c129e201137e00a399e742d6f52c97a0189c))
- **specs:** correct stale findings in v0.5 topology spec ([154fd63](https://github.com/nicsuzor/academicOps/commit/154fd6375a51c5450eb5cf6b033594430325d811))
- **specs:** correct two records the merge made untrue ([2b8c8c4](https://github.com/nicsuzor/academicOps/commit/2b8c8c490fa98d30ef5d0133d6723787d92288fa)), closes [#2373](https://github.com/nicsuzor/academicOps/issues/2373)
- **specs:** dist size is not a constraint ([115000d](https://github.com/nicsuzor/academicOps/commit/115000dc86291458764c4e36e00b3144b0240eeb))
- **specs:** fold plugin README pointer into the layout paragraph ([a8524ae](https://github.com/nicsuzor/academicOps/commit/a8524ae855a2dc472e72a2f550b53dbc9b764ac7))
- **specs:** govern plugin READMEs from the doc taxonomy ([67f86e2](https://github.com/nicsuzor/academicOps/commit/67f86e29710f26337b670e5abd77cb985f3820f3))
- **specs:** govern plugin READMEs from the doc taxonomy ([c4210c4](https://github.com/nicsuzor/academicOps/commit/c4210c49159b8ddd08358ae6e72319b6f7bb4196))
- **specs:** v0.5 modular topology + gate-disposition spec ([48d04de](https://github.com/nicsuzor/academicOps/commit/48d04def34d947c598a619bf6d6aa0f773612182))
- the rule channel has three delivery paths, not two ([c122b0c](https://github.com/nicsuzor/academicOps/commit/c122b0ce1baac77b4e9d5e4152bc6cd7fbada399))
- update CORE.md with established cause of [#2387](https://github.com/nicsuzor/academicOps/issues/2387) ([948ef29](https://github.com/nicsuzor/academicOps/commit/948ef29e6bd0247b3dc84a5c8c8253259233aba9))
- update ida's quiet gate docs to warn-shaped, not blocking ([9ae663e](https://github.com/nicsuzor/academicOps/commit/9ae663e694bdb7247e059036045db44a460eb836))
- **v0.4:** reconcile hook/enforcement specs with shipped code ([103de19](https://github.com/nicsuzor/academicOps/commit/103de19c32ae721fada35fb25bda6f625266c6ad))
- **v0.4:** reconcile hook/enforcement specs with shipped code ([6ad4580](https://github.com/nicsuzor/academicOps/commit/6ad458098bdcf66e372dab69fa068655cc136e44))
- **v0.4:** redirect deleted ENFORCEMENT-MAP.md references to enforcement.md ([1857fb8](https://github.com/nicsuzor/academicOps/commit/1857fb812cb9accdda40651ef505afaa72a02fde))
- worker proves, dispatcher bounces ([067a01f](https://github.com/nicsuzor/academicOps/commit/067a01f0a73c65aabf09fe6757b330bd8499d747))

### CI/CD

- build dist before pytest so shipped-artifact tests actually run ([c433d70](https://github.com/nicsuzor/academicOps/commit/c433d70ff9dc2092a6c7379713029a5c2b950346))

### Build System

- **agy:** reconcile the reapplied pkb MCP fix with the shipped-config sweep ([f41e191](https://github.com/nicsuzor/academicOps/commit/f41e191634defd7496e35042801f951f161c10fd))

### Tests

- restore ida Stop-gate message-fidelity coverage, warn-shaped ([00934dd](https://github.com/nicsuzor/academicOps/commit/00934dd03cb7145b941f2762a7cdd69dcbc6cc08))
- restore suite to green after the lib/hooks consolidation ([35bd591](https://github.com/nicsuzor/academicOps/commit/35bd591307d391089457592bb192b96f98b01ea3))
- skip manifest checks on an unbuilt tree instead of erroring at collection ([9330369](https://github.com/nicsuzor/academicOps/commit/9330369019fd1691e137a9b6367cb28fa83ace6d))
- skip manifest checks on an unbuilt tree instead of erroring at collection ([798a79a](https://github.com/nicsuzor/academicOps/commit/798a79a7cec2054f9a183975725fe7a0987886e5))
- **transcripts:** align assertions with Markdown carrying text verbatim ([9b89796](https://github.com/nicsuzor/academicOps/commit/9b8979677aeb776e4319d54c02d8e38f1d095ee5)), closes [#2373](https://github.com/nicsuzor/academicOps/issues/2373)

### Miscellaneous

- **agents:** strip dangling Curia reference from qa.agent.md ([14582da](https://github.com/nicsuzor/academicOps/commit/14582da3289a20b410465a12f6b54d64d2bf908a))
- **dev:** release 0.3.80 ([6f2f7d1](https://github.com/nicsuzor/academicOps/commit/6f2f7d16aea4b12f72aa115c88e9861da3c509f3))
- **dev:** release 0.3.81 ([33f9e41](https://github.com/nicsuzor/academicOps/commit/33f9e41d4ef6f66d239ad690e4bf2d2cf8192a84))
- **dev:** release 0.3.81 ([c0c5923](https://github.com/nicsuzor/academicOps/commit/c0c59234ade9eed6ade6d9a619c8d66945144c8a))
- drop agent scratch workspaces committed under .agents/ ([226cb7e](https://github.com/nicsuzor/academicOps/commit/226cb7eed41e8bfad4d0b2b24c5b1b831469c44b))
- **instructions:** revise all agent & skill instruction files to prompting best practices ([b7f3c6e](https://github.com/nicsuzor/academicOps/commit/b7f3c6e0ab7a55ae4ecfb4f6d700c06339eb53e7))
- remove [@include](https://github.com/include) functionality and inline single-use doctrines ([7e6519b](https://github.com/nicsuzor/academicOps/commit/7e6519b056867bb721d8b61c9299626c8a6171a1))
- update uv.lock for release ([a1c751e](https://github.com/nicsuzor/academicOps/commit/a1c751edb711c271b324b8f10902d7b115497626))
- update uv.lock for release ([3f7517b](https://github.com/nicsuzor/academicOps/commit/3f7517b0939a83838c6e2bb89259d5333c4a70ac))
- update version to v0.7.0 ([544b151](https://github.com/nicsuzor/academicOps/commit/544b15113af96dae008594276ad470021bb0829a))

## [0.7.0](https://github.com/nicsuzor/academicOps/compare/v0.3.80...v0.3.81) (2026-08-04)

### Features

- Add unified ida-flat orchestrator ([bd74ab6](https://github.com/nicsuzor/academicOps/commit/bd74ab610d0d5b06f24c14695b3786d6501933c7))
- add unified ida-flat orchestrator for testing flat delegation hierarchy ([8b847ba](https://github.com/nicsuzor/academicOps/commit/8b847ba714924545bebbf3d88e340da8cb075644))
- **aops-jr:** restore exit_reflection gate and finalize face plugin extraction ([e9da3fc](https://github.com/nicsuzor/academicOps/commit/e9da3fc3217e23b03b2bbefce7fb40b72d0ae545))
- **diagram:** address library items from the edit scripts ([1b6d4e2](https://github.com/nicsuzor/academicOps/commit/1b6d4e21703e72a96f90b67d2e434e5b1508f257))
- **diagram:** bundle ten planning libraries ([00c9d95](https://github.com/nicsuzor/academicOps/commit/00c9d951f6a0f804d725872f263a0e9c4801ce7b))
- **diagram:** efficient .excalidraw handling, library addressing, and ten planning libraries ([5131281](https://github.com/nicsuzor/academicOps/commit/51312812a69469a15a42c3e3a2831bc9dcfd8b09))
- **diagram:** read/edit protocol + canned viewer for large .excalidraw files ([918877f](https://github.com/nicsuzor/academicOps/commit/918877f41be3598a2ab0bfb6b6bd25f0af5780f3))
- **enforcement:** take the rule roster and permission surface dark ([9f4644e](https://github.com/nicsuzor/academicOps/commit/9f4644eeca3c70ac58f2c1df5d41b01078ae9bcf))
- **hooks:** consolidate Stop-time reminders into the exit_reflection gate ([3a1efa5](https://github.com/nicsuzor/academicOps/commit/3a1efa51d45c2dc464bf3811aa3f89faf7762ba2))
- **hooks:** consolidate Stop-time reminders into the exit_reflection gate ([622cb11](https://github.com/nicsuzor/academicOps/commit/622cb1198411bf79b74e3372f67ff0e7a635bf7d))
- **hooks:** suppress verify-reminder PostToolUse hook for background Agent launches ([430e3b9](https://github.com/nicsuzor/academicOps/commit/430e3b9ca03e10ebc20d0507303a1624448d5325))
- **hooks:** suppress verify-reminder PostToolUse hook for background Agent launches ([#2323](https://github.com/nicsuzor/academicOps/issues/2323)) ([06d3f9c](https://github.com/nicsuzor/academicOps/commit/06d3f9c334001c1068f443a7dfb7505ba52e4b5f))
- **packaging:** package aops-pkb as standalone installable plugin ([a0b3d4d](https://github.com/nicsuzor/academicOps/commit/a0b3d4daee0f0a4b5e5a17b9ea6857421f8d0d4f))
- **pkb:** ship the task pipeline -- capture, situate, brief, reconcile ([18eb80b](https://github.com/nicsuzor/academicOps/commit/18eb80b4afb71c265451141ec856d3a4c98cef80))
- **polecat:** relocate polecat dispatch into core + rescope aops-jr ([abef6b4](https://github.com/nicsuzor/academicOps/commit/abef6b4a39fe1d3bc25920d194fd87d89d23b9c6))
- **polecat:** relocate polecat dispatch into core + rescope aops-jr ([e2ec427](https://github.com/nicsuzor/academicOps/commit/e2ec427314e15c534c06894396b004244490eb4c))
- **polecat:** require git identity in polecat.yaml with no host env fallback ([15f1bdc](https://github.com/nicsuzor/academicOps/commit/15f1bdcc5b3ca2e4d1df6d9bafd383d41a9cdd41))
- **polecat:** resolve isolated workspace HEAD and origin from canonical_dir ([a5a02c6](https://github.com/nicsuzor/academicOps/commit/a5a02c6f40e4d9f5d23a9df8a0568c7e913919ae))
- **polecat:** set push.autoSetupRemote=true on local clone ([c7dceb9](https://github.com/nicsuzor/academicOps/commit/c7dceb9cfe05309ea35d51c068dea2bdd1ed1d8c))
- **pr-reviewer:** add enforcement-change doc-currency check ([749a2ee](https://github.com/nicsuzor/academicOps/commit/749a2ee5e30d34488dbf033bcfc4edfb94ec7978))
- **pr-reviewer:** add enforcement-change doc-currency check ([8cb7d57](https://github.com/nicsuzor/academicOps/commit/8cb7d5753bd0d0e27c62a6b2007285630691669e))
- **v0.5:** install ergonomics for aops-jr and reflexes-cope optional plugins ([1de9abd](https://github.com/nicsuzor/academicOps/commit/1de9abd2526ac003be643b1bcd7e093524c00595))
- **v0.5:** redirect PR [#2306](https://github.com/nicsuzor/academicOps/issues/2306) to reflexes-cope plugin and strip core quality gates ([af17e3b](https://github.com/nicsuzor/academicOps/commit/af17e3bf14f29a973802d131ace3cbd4f3fbd870))
- **v0.5:** redirect PR [#2306](https://github.com/nicsuzor/academicOps/issues/2306) to reflexes-cope plugin and strip core quality gates ([a9e7e13](https://github.com/nicsuzor/academicOps/commit/a9e7e1350d2ad72d3e0bd8dd717d00ec9952f5a6))

### Bug Fixes

- address Copilot review comments on ida-flat PR ([9bcc99f](https://github.com/nicsuzor/academicOps/commit/9bcc99f49ce26ba7adef2fdfe489f70125728496))
- **agents:** break agent/skill fork cycles and repair the hearsay handler ([b2de4b1](https://github.com/nicsuzor/academicOps/commit/b2de4b1f59511faf70f392567b9506b7832038c4))
- **aops-jr:** configure hatchling build to allow empty package list ([#2324](https://github.com/nicsuzor/academicOps/issues/2324)) ([a7923ba](https://github.com/nicsuzor/academicOps/commit/a7923ba5bd8aced91ba2dc2fa74794104a6d6e11))
- **aops-jr:** stop building aops-jr as a wheel -- package = false ([2849438](https://github.com/nicsuzor/academicOps/commit/2849438efc026968c9fa60b792218d245f67dc36))
- **aops-jr:** stop building aops-jr as a wheel -- package = false ([d9e46c0](https://github.com/nicsuzor/academicOps/commit/d9e46c05b6ad66b3e3dc2e33d04efda6db39f92d))
- **brief:** resolve the index-drift conflict and give brief a raw-note path ([12acf86](https://github.com/nicsuzor/academicOps/commit/12acf867a97b8eb18536f8da475f19fee514385d))
- **build:** clean install-dev agy plugin handling and repoint specs to orchestrate ([01a9fca](https://github.com/nicsuzor/academicOps/commit/01a9fca7f739806db4572549df12a147a71a1b84))
- **build:** clean install-dev agy plugin handling and repoint specs to orchestrate ([80baa8b](https://github.com/nicsuzor/academicOps/commit/80baa8b168745c0c1e56fbe44f4f1e43b8daff06))
- **build:** dedupe orchestrate entry in marketplace.toml from merge ([e272642](https://github.com/nicsuzor/academicOps/commit/e27264267c3aadb60258842fe5c9977639eb6dae))
- **build:** wire orchestrate into the build, fix agy hook regression, address review ([a262cf6](https://github.com/nicsuzor/academicOps/commit/a262cf611006f1495d3bfbbd4aa2355af0c4dd7c))
- **build:** wire the PKB MCP server for agy via the resolvable placeholder ([fefcb21](https://github.com/nicsuzor/academicOps/commit/fefcb21b4eaa55fea8ed17374fda976b9de407b7))
- **cloud-setup:** retry tailscale install, correct plugin install list ([463beee](https://github.com/nicsuzor/academicOps/commit/463beee523f5823c1ef414141706cd100b1eb47b))
- correct PKB tool-permission name in james and rbg ([28b4103](https://github.com/nicsuzor/academicOps/commit/28b41031fe4251ee188d3d60f761b4a75f068a60))
- **gates:** canonicalize gate_dispatch.py into aops/hooks/, remove plugin duplicates ([e25759f](https://github.com/nicsuzor/academicOps/commit/e25759fecc8e076a1eba1d3b840dc266cd8e6da6))
- **gates:** remove reflexes-cope's hand-maintained gate primitives, use canonical fan-out ([6b70ee5](https://github.com/nicsuzor/academicOps/commit/6b70ee555f5a79894fcf8e7c4a2f02e3249c1714))
- **harness:** headless non-interactive fail-fast + PEP420 hooks namespace -- recovered from undelivered worker run ([72781ce](https://github.com/nicsuzor/academicOps/commit/72781cee9d30ec47dcb9fe4db6918699516594e0))
- **hooks:** restore the Stop registrations and rbg's ruleset advisory ([fd346e4](https://github.com/nicsuzor/academicOps/commit/fd346e4b3c1cfe190c3d144697dd1f8eda34f530))
- **hooks:** use datetime.UTC alias in the hook-fire log timestamp ([f6c3de9](https://github.com/nicsuzor/academicOps/commit/f6c3de9c206893bd0416e97cfa664f5301396b10))
- **hooks:** write polecat-session-hooks.jsonl on every hook fire ([e19c252](https://github.com/nicsuzor/academicOps/commit/e19c2523a5e9dd50f98804c2412e0067b85da8bd))
- **lint:** widen refcheck to root-level docs; fix stale copilot-instructions claims ([9f6f840](https://github.com/nicsuzor/academicOps/commit/9f6f840355fbb43f0515f624503d921c4f79ef9d))
- make the credential-isolation message truthful ([73529b0](https://github.com/nicsuzor/academicOps/commit/73529b0ee77aaa5e86a8a526a31a223530151a28))
- narrow sessionId so basedpyright accepts it, and run it in make lint ([f9ef1c8](https://github.com/nicsuzor/academicOps/commit/f9ef1c88f3e53dd242203d4a7af1c4adb6fe667f))
- **pkb:** /q places captured work properly; drop carried-forward scars ([20514f8](https://github.com/nicsuzor/academicOps/commit/20514f84d5281eb0421b4eddcdd8daff0f28451a))
- **pkb:** cut on who does the work, not on whether it blocks ([5b11d74](https://github.com/nicsuzor/academicOps/commit/5b11d741c24d506c323ff8d8e333ba42cd89dc40))
- **polecat:** a loopback service URL was unreachable from every container ([325c7e6](https://github.com/nicsuzor/academicOps/commit/325c7e63271dd416ab0d18c9efda82e7620f717c))
- **polecat:** add harness delivery guard against uncommitted changes and unpushed commits ([684ecb7](https://github.com/nicsuzor/academicOps/commit/684ecb78b4f9b1d1fc471bb9268b742045d79532))
- **polecat:** interpolate resolved polecat_home in workspace error ([a2f238b](https://github.com/nicsuzor/academicOps/commit/a2f238b2b58a31cea0174940b009222badea5ddc))
- **polecat:** interpolate resolved polecat_home in workspace error ([64dc3b0](https://github.com/nicsuzor/academicOps/commit/64dc3b041b44e891b7bbf667de643d8dac39063c))
- **polecat:** isolate worker workspace via per-session git worktree ([ac8a6bb](https://github.com/nicsuzor/academicOps/commit/ac8a6bb29d0aa412a699da9b0c86d2959d8cfcf4))
- **polecat:** isolate workspaces via standalone clone, not linked worktree ([eb39a0e](https://github.com/nicsuzor/academicOps/commit/eb39a0ee0f7a7015b0864028b1a176bb03e9f44f))
- **polecat:** supply git_identity in test mocks and type annotations ([213ba83](https://github.com/nicsuzor/academicOps/commit/213ba83d88e34d83b5ce1e9dd82451e1a7dc1239))
- **provenance:** widen _load_json's catch so a bad registry can't drop the handler ([e6e124a](https://github.com/nicsuzor/academicOps/commit/e6e124aadfe6def84bc5b76555b9ebee471d4b98))
- reconstruct whole sessions, and let an empty session come back ([97138d6](https://github.com/nicsuzor/academicOps/commit/97138d6cf6d7c57483330f5e3e3b04fb3b2178b2))
- redact the sidecar's values, not its serialised text ([0f0e4bb](https://github.com/nicsuzor/academicOps/commit/0f0e4bba51b956400a01ba9ebae9f63f45b66453))
- repair live v0.6 defects found by self-test diagnosis and PR review ([b7eb711](https://github.com/nicsuzor/academicOps/commit/b7eb71153adc6e7c5fd3cf386d6ed8e15cf6258f))
- satisfy ruff import ordering in orchestrate hooks ([dc916a2](https://github.com/nicsuzor/academicOps/commit/dc916a24abbfd13cc75b02aff322e488787025e2))
- **telemetry:** stop reporting against a denominator a hook can't observe ([c925263](https://github.com/nicsuzor/academicOps/commit/c9252639277985b2f4d5106e952a611760d7a6a4))
- **tests:** update aops-jr/polecat -&gt; aops/polecat import paths post-relocation ([65b1f96](https://github.com/nicsuzor/academicOps/commit/65b1f96e59dd956478fc1540f530d109c5f01d01))
- **transcripts:** reinstate secret redaction and fail the aops-ts sync closed ([1e5ef49](https://github.com/nicsuzor/academicOps/commit/1e5ef491b3f32420fdc55cc6351d09f6225062c1))
- **transcripts:** reinstate secret redaction, fail aops-ts sync closed ([48ed4f2](https://github.com/nicsuzor/academicOps/commit/48ed4f26e6de13376774bbafcb95e9138721afae))
- **v0.5:** repoint core hooks to shipped files, dedupe PostToolUse, fix topology spec, add INSTALL.md ([82b1b34](https://github.com/nicsuzor/academicOps/commit/82b1b34ad54197d4c3c2913593cf05ba2f6f05c0))
- **workflows:** investigation composed an empty review set and halted brief ([bb23d55](https://github.com/nicsuzor/academicOps/commit/bb23d5520db6bc74dd914628fdbea83fcab59d45))

### Performance Improvements

- **docker:** order polecat image layers by invalidation frequency ([6e13894](https://github.com/nicsuzor/academicOps/commit/6e138940589bb18f85f8554c0a9d0726183f51ca))

### Code Refactoring

- **diagram:** drop the v1 libraries ([b4ccbd8](https://github.com/nicsuzor/academicOps/commit/b4ccbd890d1d74751a829e0db060be9db9886f4c))
- **gates:** establish single canonical source for gate primitives and strip build artifacts from plugins ([6243c4a](https://github.com/nicsuzor/academicOps/commit/6243c4ad52789ef713e8caa466069ab07def199b))
- **ida:** plan becomes strategize and moves to ida ([08215b8](https://github.com/nicsuzor/academicOps/commit/08215b85fc100c907b6094b63d620e8fad6c9d42))
- **instructions:** decouple brief's review gate and dispatch's own rules ([59301f8](https://github.com/nicsuzor/academicOps/commit/59301f831f4a16bc6f8ff5ee4884a136f4b0c373))
- **instructions:** fold situate into brief, cut library cookbooks ([ced61e0](https://github.com/nicsuzor/academicOps/commit/ced61e026b631b719acbca7b1b2c62a108ec276a))
- **instructions:** v0.7 instruction–design alignment audit ([d4aae7f](https://github.com/nicsuzor/academicOps/commit/d4aae7f61c8d6bf4608c3acbd7986adf75826620))
- **instructions:** v0.7 instruction–design alignment audit (−6,908 lines, −38%) ([b60072b](https://github.com/nicsuzor/academicOps/commit/b60072b3754698130b8070da3258f3a314e95cc8))
- Migrate doctrine to axioms and remove includes from agents ([e3b3666](https://github.com/nicsuzor/academicOps/commit/e3b3666241e572261eae50b5aaf28d64c15b848f))
- **pkb:** merge workflow into brief; brief composes and stops ([98359b9](https://github.com/nicsuzor/academicOps/commit/98359b91d05d27c13699f14a1d71539d73e2e0fc))
- **polecat:** drift cleanup -- no dispatch exceptions, no settings-mirror tests ([ad922dc](https://github.com/nicsuzor/academicOps/commit/ad922dc41d673ffaaf651a4d255790cd54614168))
- reorganise into a shared core with six plugins ([32695d9](https://github.com/nicsuzor/academicOps/commit/32695d9eff822ddfa31b04dc20d2ec01e1d0d17d))
- v0.6 reorganise into a shared core with six plugins ([f3f44bf](https://github.com/nicsuzor/academicOps/commit/f3f44bfd0e4b5b97e0c01a47f6d8445bb49b94a5))

### Documentation

- **debug:** document double-dash flag separation and response assertions in debug skill ([f0b2748](https://github.com/nicsuzor/academicOps/commit/f0b2748439e101e8d0f9156636045a81bba8c85a))
- **debug:** require verifying model response string in section 3 ([6277788](https://github.com/nicsuzor/academicOps/commit/627778861fa5b4d810f357fd188efb601a847f5f))
- **doctrine:** named-teammate spawns cannot carry a return contract ([2855822](https://github.com/nicsuzor/academicOps/commit/2855822e668d16f576969fedc8f96390f3b6f68d))
- **enforcement:** update enforcement.md currency for reflexes-cope advisory evaluator ([dcb29c7](https://github.com/nicsuzor/academicOps/commit/dcb29c71c13b04ec02fde081f67a70171db2d6ed))
- **packaging:** resolve doctrine-source deferral in v0.5 topology spec ([1364edf](https://github.com/nicsuzor/academicOps/commit/1364edff4a72f2508cb99c18e2d2ee25f5a7ce37))
- plugin-rename drift, rbg stop-gate contradiction, dangling refs ([9bc918e](https://github.com/nicsuzor/academicOps/commit/9bc918e4aa89005f9cd16ebac63ae2c9b26431fe))
- **polecat:** document POLECAT_AGENT_HOME in the agy dev-loop ([6463d05](https://github.com/nicsuzor/academicOps/commit/6463d05281bcba51a2715566e6543d38f6e914af))
- **polecat:** document seed-delivery verification guard ([6235dfc](https://github.com/nicsuzor/academicOps/commit/6235dfc140b7b0427abf6ea0edb0f5a8167c07b5))
- **polecat:** document seed-delivery verification guard ([93df470](https://github.com/nicsuzor/academicOps/commit/93df470a528540f7fc33877367841124d0685ba8))
- **polecat:** fix agy transcript path in tmux-interactive-driving spec ([c4788cf](https://github.com/nicsuzor/academicOps/commit/c4788cf9bffd11e338934f8b0444f90ad39cbfd7))
- **readme:** repoint stale aops-jr/polecat + aops-pkb/agents paths to v0.5 layout ([475869e](https://github.com/nicsuzor/academicOps/commit/475869e34a7b48e1004c4d17bd36f411f124f2ba))
- repoint references that moved, remove those with no successor ([1142b0a](https://github.com/nicsuzor/academicOps/commit/1142b0ad8c5c37ec2d09c2ef2b3d8ca6ddcb27ae))
- **skills:** field-test -- end-to-end validation guide as goals and checks ([370e25c](https://github.com/nicsuzor/academicOps/commit/370e25c6f305a5f9b636f6ecd4c7745433e2747d))
- **skills:** field-test §11 -- publish grades on the wired map ([3dffc3c](https://github.com/nicsuzor/academicOps/commit/3dffc3c3e24b3ea4c80c911382840e35bfd3ce77))
- **specs:** add v0.5 modular topology + gate disposition spec ([fb42f21](https://github.com/nicsuzor/academicOps/commit/fb42f21e7d119563ec4d33eda07c3a2773a7b34e))
- **specs:** apply strategic-review findings to v0.5 topology spec ([77cdeeb](https://github.com/nicsuzor/academicOps/commit/77cdeeb20507ad7a28c8478a839a00272f052dc1))
- **specs:** correct stale findings in v0.5 topology spec ([d047c12](https://github.com/nicsuzor/academicOps/commit/d047c129e201137e00a399e742d6f52c97a0189c))
- **specs:** correct stale findings in v0.5 topology spec ([154fd63](https://github.com/nicsuzor/academicOps/commit/154fd6375a51c5450eb5cf6b033594430325d811))
- **specs:** dist size is not a constraint ([115000d](https://github.com/nicsuzor/academicOps/commit/115000dc86291458764c4e36e00b3144b0240eeb))
- **specs:** fold plugin README pointer into the layout paragraph ([a8524ae](https://github.com/nicsuzor/academicOps/commit/a8524ae855a2dc472e72a2f550b53dbc9b764ac7))
- **specs:** govern plugin READMEs from the doc taxonomy ([67f86e2](https://github.com/nicsuzor/academicOps/commit/67f86e29710f26337b670e5abd77cb985f3820f3))
- **specs:** govern plugin READMEs from the doc taxonomy ([c4210c4](https://github.com/nicsuzor/academicOps/commit/c4210c49159b8ddd08358ae6e72319b6f7bb4196))
- **specs:** v0.5 modular topology + gate-disposition spec ([48d04de](https://github.com/nicsuzor/academicOps/commit/48d04def34d947c598a619bf6d6aa0f773612182))
- update ida's quiet gate docs to warn-shaped, not blocking ([9ae663e](https://github.com/nicsuzor/academicOps/commit/9ae663e694bdb7247e059036045db44a460eb836))
- **v0.4:** reconcile hook/enforcement specs with shipped code ([103de19](https://github.com/nicsuzor/academicOps/commit/103de19c32ae721fada35fb25bda6f625266c6ad))
- **v0.4:** reconcile hook/enforcement specs with shipped code ([6ad4580](https://github.com/nicsuzor/academicOps/commit/6ad458098bdcf66e372dab69fa068655cc136e44))
- **v0.4:** redirect deleted ENFORCEMENT-MAP.md references to enforcement.md ([1857fb8](https://github.com/nicsuzor/academicOps/commit/1857fb812cb9accdda40651ef505afaa72a02fde))
- worker proves, dispatcher bounces ([067a01f](https://github.com/nicsuzor/academicOps/commit/067a01f0a73c65aabf09fe6757b330bd8499d747))

### CI/CD

- build dist before pytest so shipped-artifact tests actually run ([c433d70](https://github.com/nicsuzor/academicOps/commit/c433d70ff9dc2092a6c7379713029a5c2b950346))

### Build System

- **agy:** reconcile the reapplied pkb MCP fix with the shipped-config sweep ([f41e191](https://github.com/nicsuzor/academicOps/commit/f41e191634defd7496e35042801f951f161c10fd))

### Tests

- restore ida Stop-gate message-fidelity coverage, warn-shaped ([00934dd](https://github.com/nicsuzor/academicOps/commit/00934dd03cb7145b941f2762a7cdd69dcbc6cc08))
- restore suite to green after the lib/hooks consolidation ([35bd591](https://github.com/nicsuzor/academicOps/commit/35bd591307d391089457592bb192b96f98b01ea3))
- skip manifest checks on an unbuilt tree instead of erroring at collection ([9330369](https://github.com/nicsuzor/academicOps/commit/9330369019fd1691e137a9b6367cb28fa83ace6d))
- skip manifest checks on an unbuilt tree instead of erroring at collection ([798a79a](https://github.com/nicsuzor/academicOps/commit/798a79a7cec2054f9a183975725fe7a0987886e5))

### Miscellaneous

- **agents:** strip dangling Curia reference from qa.agent.md ([14582da](https://github.com/nicsuzor/academicOps/commit/14582da3289a20b410465a12f6b54d64d2bf908a))
- **instructions:** revise all agent & skill instruction files to prompting best practices ([b7f3c6e](https://github.com/nicsuzor/academicOps/commit/b7f3c6e0ab7a55ae4ecfb4f6d700c06339eb53e7))

## [0.3.80](https://github.com/nicsuzor/academicOps/compare/v0.3.79...v0.3.80) (2026-07-21)

### Features

- add install-cowork-windows target, fix empty-username silent skip ([#2265](https://github.com/nicsuzor/academicOps/issues/2265)) ([7b38529](https://github.com/nicsuzor/academicOps/commit/7b385298a53e23d85eb0c35920bb69727ca878aa))
- **agents:** add add-rule skill; wire CLAUDE.md into .agents/CORE.md ([ddb0cb7](https://github.com/nicsuzor/academicOps/commit/ddb0cb7ed662757f067ded758f50903e95971e39))
- **agents:** add agent-side capability & constraint map ([#2298](https://github.com/nicsuzor/academicOps/issues/2298)) ([3e59596](https://github.com/nicsuzor/academicOps/commit/3e59596acca6a5cc94df04bec04105c7c2199502))
- **aops-jr:** extract polecat CLI and dispatch skill into standalone coordinator plugin ([44aef03](https://github.com/nicsuzor/academicOps/commit/44aef037195f05b0d092e549a5bd82f4633a050f))
- **aops-jr:** wire into build/marketplace pipeline; record debug + packaging decisions ([#2272](https://github.com/nicsuzor/academicOps/issues/2272)) ([0c31d08](https://github.com/nicsuzor/academicOps/commit/0c31d088835d16db50d784f22188659da82e6ced))
- **aops:** add aops:debug skill for interactive polecat debugging ([44c5e0d](https://github.com/nicsuzor/academicOps/commit/44c5e0d4de763b041641b336de86ec8445ed4bb8))
- **daily:** reconceive daily note within consolidated cognitive-prosthesis layer ([d56c211](https://github.com/nicsuzor/academicOps/commit/d56c2115f7d16a76aef4ad29cbc7b3ca68f1302b))
- **daily:** reconceive daily note within consolidated cognitive-prosthesis layer (supersedes [#2293](https://github.com/nicsuzor/academicOps/issues/2293)) ([05795ad](https://github.com/nicsuzor/academicOps/commit/05795ad396100531600962711548e378eab5642b))
- **hooks:** minimal function-per-gate hook/gate system ([#2248](https://github.com/nicsuzor/academicOps/issues/2248)) ([2828481](https://github.com/nicsuzor/academicOps/commit/2828481680eae5e4e346d16a70750bde7b934aa6))
- **polecat:** forward options/prompts through to inner agent, default --task to /pull ([65cc921](https://github.com/nicsuzor/academicOps/commit/65cc921e3bd26ef8b0fcffde43d821b5a5ecff0e))
- **transcripts:** Claude adapter wrapping claude-code-log + tolerant loader + contract/snapshot tests ([0babfce](https://github.com/nicsuzor/academicOps/commit/0babfce975a4ce7f918bc8e952909a2c5f9218fe))
- **transcripts:** implement Layer B domain modules, runner, cron script, and specs ([c5e6097](https://github.com/nicsuzor/academicOps/commit/c5e60974764112b7bfdf18be27c8ce2f75eba3c2))
- **transcripts:** implement Layer B domain modules, runner, cron script, and specs ([d53a76f](https://github.com/nicsuzor/academicOps/commit/d53a76f16be32abc0dd6644aea3bbf77ccdfb433))
- **transcripts:** implement normalized model and agy adapter behind uniform interface ([#2267](https://github.com/nicsuzor/academicOps/issues/2267)) ([ae1144e](https://github.com/nicsuzor/academicOps/commit/ae1144e6d7bd3779c1b166b2e7ea2d5e6ef957bd))
- **workflows:** format Markdown files and clean whitespace ([5fc3189](https://github.com/nicsuzor/academicOps/commit/5fc31898fb2301421178e7827cb67fb0d304c6f2))
- **workflows:** implement PKB workflow-template discovery/loading for pauli decompose ([21f6031](https://github.com/nicsuzor/academicOps/commit/21f6031a0a1c4adff5571843d0ec61d4a1a6f0f0))
- **workflows:** implement PKB workflow-template discovery/loading for pauli decompose ([6e9e2ce](https://github.com/nicsuzor/academicOps/commit/6e9e2cee7d74cea16436113ce3b683bdd83ba989))

### Bug Fixes

- **agents:** use canonical double-underscore MCP tool glob names ([#2247](https://github.com/nicsuzor/academicOps/issues/2247)) ([cb351ec](https://github.com/nicsuzor/academicOps/commit/cb351ec0e7cd6b5c6cc296093e57f596896946f6))
- **aops-jr:** fail fast on unrecognized leading flags in `polecat run` ([88a6cf9](https://github.com/nicsuzor/academicOps/commit/88a6cf9a059a16903d262a9795abab557b39e676))
- **aops-jr:** fail fast on unrecognized leading flags in polecat run ([290bdc8](https://github.com/nicsuzor/academicOps/commit/290bdc8f9165fece2ea5c88cca6edb952199c722))
- **aops-jr:** repoint test + doc refs to relocated polecat under aops-jr ([#2271](https://github.com/nicsuzor/academicOps/issues/2271)) ([f285372](https://github.com/nicsuzor/academicOps/commit/f28537205c4c3e37910a134259a0c0766cfe5f77))
- **aops-jr:** resolve installed-plugin root at runtime, not $AOPS repo path ([#2274](https://github.com/nicsuzor/academicOps/issues/2274)) ([faf98c4](https://github.com/nicsuzor/academicOps/commit/faf98c4fbf6a07075d807050f09e6ed9293af4e6))
- **build:** drop redundant autoMode manifest key to clear validate warning ([97facd7](https://github.com/nicsuzor/academicOps/commit/97facd7b8b5ec7a1bf873657ff73f3a49d834933))
- **dispatch:** mandate skill-mediated dispatch + sibling-task PR bundling ([a7637fb](https://github.com/nicsuzor/academicOps/commit/a7637fb1665df9d77b05e1cb34e40be77d349a93))
- **dispatch:** mandate skill-mediated dispatch + sibling-task PR bundling ([795ede6](https://github.com/nicsuzor/academicOps/commit/795ede6de0dc496dea20c42b1afd32f06874e0ec))
- **docs:** repoint 7 unambiguous stale aops refs ([20bab0e](https://github.com/nicsuzor/academicOps/commit/20bab0e818234aadca4c4e442251fe7788119841))
- **hooks:** rephrase SubagentStop honesty reminder as re-output, not self-audit ([d1d50a3](https://github.com/nicsuzor/academicOps/commit/d1d50a3fda7ab1dd68c3c42bf9ae3912011c980c))
- **launchd:** remove hardcoded machine paths from envvars plist ([#2254](https://github.com/nicsuzor/academicOps/issues/2254)) ([598afdb](https://github.com/nicsuzor/academicOps/commit/598afdb6de398275cfcc17b854fe61be35b0cfcc))
- **macos:** restore launchd gh-auth injection + session-scoped SSH isolation ([#2251](https://github.com/nicsuzor/academicOps/issues/2251)) ([7bea600](https://github.com/nicsuzor/academicOps/commit/7bea600aff4173cf502a84deab2081a3e04d377f))
- **pkb:** finish dead PKB-prefix sweep on operational surfaces ([f5e01a5](https://github.com/nicsuzor/academicOps/commit/f5e01a511e073cb96c6350fca29b8f74e7ab5c94))
- **pkb:** reconcile stale PKB MCP tool names to live services namespace ([4473f2c](https://github.com/nicsuzor/academicOps/commit/4473f2c8cc8e75ae7b9bf8978dada9ebcb6b925f))
- **polecat:** agy dispatch exits via --print instead of idling on --prompt-interactive ([ada9a2f](https://github.com/nicsuzor/academicOps/commit/ada9a2f2cdca2befddf83a6ca3aac8fc857ff076))
- **polecat:** cli_lite.py never requests -it without a real TTY ([fef8259](https://github.com/nicsuzor/academicOps/commit/fef8259749874ed795e8e050803b42fc21387400))
- **polecat:** make agy -t task-seed failures observable and fail-fast ([f27546b](https://github.com/nicsuzor/academicOps/commit/f27546b998bd255dfa7d730355824333d1d3765d))
- **polecat:** make agy `-t` task-seed failures observable and fail-fast ([d6c6abd](https://github.com/nicsuzor/academicOps/commit/d6c6abd0761b6d48512881e2a15a9ca456e18eee))
- **polecat:** never let local dispatch pull a stale/registry image; version-stamp SessionStart ([#2246](https://github.com/nicsuzor/academicOps/issues/2246)) ([6c298d6](https://github.com/nicsuzor/academicOps/commit/6c298d692e6e7bdfbac01f25c14465960cb78d73))
- **polecat:** put --print-timeout before --print in agy headless dispatch ([75563e6](https://github.com/nicsuzor/academicOps/commit/75563e6124a167720d1c9ac68783711011db47f0))
- **polecat:** reapply lost agy dispatch fix -- prompt-interactive, log-file, mount pre-creation ([43be417](https://github.com/nicsuzor/academicOps/commit/43be417cf5816b85bf279cbe91cfb849a785039e))
- **polecat:** regenerate minimal ~/.gemini/settings.json instead of copying host verbatim ([6c056cd](https://github.com/nicsuzor/academicOps/commit/6c056cd4cd902f0079b5ba9dfcd041ffe01b9b51))
- **polecat:** rename cli_lite.py to cli.py, fix stale crew/nuke doc refs ([732b881](https://github.com/nicsuzor/academicOps/commit/732b881fc6d9b24bef55a641aedad6bf3bd5ea68))
- **polecat:** reorder --print-timeout before --print in agy headless dispatch ([049f26e](https://github.com/nicsuzor/academicOps/commit/049f26eb1f01cbe56d65598d6073266ff332e9bb))
- **polecat:** restore plugin activation and PKB MCP config in polecat images ([#2249](https://github.com/nicsuzor/academicOps/issues/2249)) ([9fefc43](https://github.com/nicsuzor/academicOps/commit/9fefc4302b77b1ac3eb1f101ff98d99f78781cb6))
- **polecat:** stop leaking host Gemini/Antigravity credentials into containers ([7469d75](https://github.com/nicsuzor/academicOps/commit/7469d756d9028acf77dd277b47cd5503b9a35b5a))
- remove Docker socket access by default, add opt-in mechanism ([2ed7304](https://github.com/nicsuzor/academicOps/commit/2ed73047a3289e2c7ba34f82435d66f76c2ae3b6))
- **specs:** strip dated debug narration from specs, cite doc-taxonomy ([#2242](https://github.com/nicsuzor/academicOps/issues/2242)) ([862d023](https://github.com/nicsuzor/academicOps/commit/862d02351e218660a1591f331c35b84ec9a95845))
- **transcripts:** surface tool results, solve truncation, and add cost fields ([#2297](https://github.com/nicsuzor/academicOps/issues/2297)) ([fb9bd53](https://github.com/nicsuzor/academicOps/commit/fb9bd53427f7b5158598289eb30b1014d612fd3b))
- update build workflow ([65eeaaa](https://github.com/nicsuzor/academicOps/commit/65eeaaad3dd1605d51d6eda575443c6b3a487659))

### Documentation

- create skill capability and constraint map ([#2296](https://github.com/nicsuzor/academicOps/issues/2296)) ([6f2972b](https://github.com/nicsuzor/academicOps/commit/6f2972bd04afddf0ab847429bae68d895b6c72d6))
- **flow-map:** add specs/FLOW-MAP.md -- component/trigger SSoT + README link ([#2268](https://github.com/nicsuzor/academicOps/issues/2268)) ([f7b4bfc](https://github.com/nicsuzor/academicOps/commit/f7b4bfc62df399917e84ba46b2a1b2181fca08fd))
- merge aops/README into root README, correct stale architecture claims ([9edb1e6](https://github.com/nicsuzor/academicOps/commit/9edb1e614be7763a6c9c0c7b46b71e11d5288878))
- **polecat:** fix stale crew/nuke references, flag architecture gap ([b321d30](https://github.com/nicsuzor/academicOps/commit/b321d3074d3fc965fc0294abc3a5d99bf6360e8d))
- **polecat:** fold agy-debugging lessons into debug skill and specs ([64c3569](https://github.com/nicsuzor/academicOps/commit/64c35699da2d41873ef5fb6767c08f171cdccf80))
- **polecat:** move tmux-driving mechanics from README to a spec ([7265e5c](https://github.com/nicsuzor/academicOps/commit/7265e5c9f43f6270225d666d4cba88fd3ee1f1f5))
- **specs:** complete worker-contract reframe across remaining specs and skills ([49fb578](https://github.com/nicsuzor/academicOps/commit/49fb578fef5b566d6464928c7b51845e6c141c73))
- **specs:** de-emphasise review-independence per 2026-07-19 ruling ([daab20b](https://github.com/nicsuzor/academicOps/commit/daab20bd0b7fb6799c0a33c2e2a487906e131efe))
- **specs:** fold unified worker-contract reframe into FLOW-MAP + reconcile overlapping specs/skills ([67d9e17](https://github.com/nicsuzor/academicOps/commit/67d9e1721f5040562c551fbca5be826926fb1681))
- **workflows:** migrate gates to PKB templates to match v0.4 plan ([464a765](https://github.com/nicsuzor/academicOps/commit/464a765d8499afce8cf1fee1bf2e449e01c81397))
- **workflows:** Migrate workflow gates to PKB templates ([3a7e587](https://github.com/nicsuzor/academicOps/commit/3a7e5872ec50aa696336e70e71a5f8e4f7b701f6))

### Tests

- **transcripts:** land anonymized Claude and agy transcript fixtures ([2377634](https://github.com/nicsuzor/academicOps/commit/23776346bce7bdbb8672e0a066e2ad2d1e209052))
- **transcripts:** re-anonymize username and PKB ID leaks ([e706b45](https://github.com/nicsuzor/academicOps/commit/e706b45970ac98cfbff986c970d49df9c80df03b))

### Miscellaneous

- retire Gemini CLI as a supported client surface ([#2252](https://github.com/nicsuzor/academicOps/issues/2252)) ([57ca2a6](https://github.com/nicsuzor/academicOps/commit/57ca2a6f2407fb687d2b84d8c70995fb05b14af5))
- **transcripts:** drop scheduled drift workflow, rely on the pytest ([#2266](https://github.com/nicsuzor/academicOps/issues/2266)) ([5ffea69](https://github.com/nicsuzor/academicOps/commit/5ffea699a1f025abe149f72b145427ac2188fc33))
- **v0.4:** normalize services MCP rename + aops→aops consolidation ([5910671](https://github.com/nicsuzor/academicOps/commit/591067125cce0495aff682d2867a4490da26438e))

## [0.3.79](https://github.com/nicsuzor/academicOps/compare/v0.3.78...v0.3.79) (2026-07-13)

### Features

- **actions:** add rbg PR review workflow triggered by label ([0e58bfa](https://github.com/nicsuzor/academicOps/commit/0e58bfa957e1db88f780109c9028c5fbb5664a09))
- **aops-extras:** implement workflow-system pipeline skills ([c7f109d](https://github.com/nicsuzor/academicOps/commit/c7f109d288743d22ee485e7ed9e0635be9ad691d))
- **aops:** add polecat container certification track to E2E workflow ([#2209](https://github.com/nicsuzor/academicOps/issues/2209)) ([4663f82](https://github.com/nicsuzor/academicOps/commit/4663f820e3c447d9affd56765c46c9c8132d7555))
- **gates:** consolidate exit-reflection Stop gate, retire turn-based rbg counter ([#2223](https://github.com/nicsuzor/academicOps/issues/2223)) ([9554982](https://github.com/nicsuzor/academicOps/commit/9554982ac8ef2f6ed1977fbfb4136af5765a0f07))
- **install:** local dev installs aops-extras/aops-pkb too; hard-fail all plugins ([d37554f](https://github.com/nicsuzor/academicOps/commit/d37554f01a0d1ebf2cc0f5696feb6dc5e96407d2))
- **planner:** hydrate Context section from PKB history at decomposition ([#2219](https://github.com/nicsuzor/academicOps/issues/2219)) ([eb2af40](https://github.com/nicsuzor/academicOps/commit/eb2af407691a5eafeaebe73a55eed398f0603eb4))
- **polecat:** add dev-loop harness for live plugin testing on claude+agy ([8898071](https://github.com/nicsuzor/academicOps/commit/889807120c2801638bbad98d7293dbfef77f22d4))
- **polecat:** add lightweight containerized agent wrapper polecat/cli_lite.py ([62e0544](https://github.com/nicsuzor/academicOps/commit/62e0544422272037aa014a0eb56c8f2ba02b4949))

### Bug Fixes

- **aops-extras:** address adversarial evaluation findings (WS8) ([3dfa773](https://github.com/nicsuzor/academicOps/commit/3dfa77383b261beae4623ddb9dbf9a588c04d1eb))
- **build:** claude hooks.json location, consolidate install-dev, wire axioms ([6f5db5e](https://github.com/nicsuzor/academicOps/commit/6f5db5e2477318a68b10e5a2bfb70e80a58aaed2))
- **commands:** repoint /q and /maintain to situate and graph-maintenance skills ([76c955e](https://github.com/nicsuzor/academicOps/commit/76c955e5353710009625ffc7cd0fc143b74786c7))
- correct stale single-prefix PKB MCP tool names in explicit-toollist agents ([#2216](https://github.com/nicsuzor/academicOps/issues/2216)) ([9f14518](https://github.com/nicsuzor/academicOps/commit/9f145189fab280b3e003edee46718343526bea4d))
- **dev-crew:** sanitize + to - in live-edit mount version paths ([#2226](https://github.com/nicsuzor/academicOps/issues/2226)) ([db06d88](https://github.com/nicsuzor/academicOps/commit/db06d885bea47aa3349ad745ed464913c4675693))
- **docker:** dist-only local build, drop aops/pkb/extras, fix enablement ([c84a952](https://github.com/nicsuzor/academicOps/commit/c84a95207a72f8599366163b4f1f670bb6a3b527))
- **hooks:** accept string tool_output on PostToolUseFailure in normalize_input ([#2215](https://github.com/nicsuzor/academicOps/issues/2215)) ([d283cce](https://github.com/nicsuzor/academicOps/commit/d283cce2065835bea8589bc315d040b7dfff8a55))
- **transcripts:** subagent identity from meta.json, backfill task_id to frontmatter ([#2213](https://github.com/nicsuzor/academicOps/issues/2213)) ([fab03b1](https://github.com/nicsuzor/academicOps/commit/fab03b12474d173aad9c8361b8c7146409eb5824))

### Documentation

- **agents:** codify personalities-not-skills doctrine + audit skill bindings ([#2217](https://github.com/nicsuzor/academicOps/issues/2217)) ([4d2b336](https://github.com/nicsuzor/academicOps/commit/4d2b336d688669200bcce8cb1c147a29620be39a))
- **aops:** pin Workflow 12 closing-pipeline evidence to an orchestrator-rendered transcript ([a6921dd](https://github.com/nicsuzor/academicOps/commit/a6921ddd36e5744c1a520d0090d9651e746de907))
- **build:** consolidate BUILD.md into specs/build-and-install.md, fix stale claims ([9d1e901](https://github.com/nicsuzor/academicOps/commit/9d1e90105a4441bb270251e953678707c1e0e4a6))
- **build:** fix cross-references after releasing.md relocation ([a51b4fe](https://github.com/nicsuzor/academicOps/commit/a51b4fef7515fc6c69f80392895405965dfcac7c))
- **build:** relocate RELEASING.md into specs/, fix cross-references ([2e2026c](https://github.com/nicsuzor/academicOps/commit/2e2026c431461b3425f3cbdd8a557374b96a24bc))
- **enforcement:** rewrite enforcement.md + siblings for v0.4 ratified plan ([154ab76](https://github.com/nicsuzor/academicOps/commit/154ab761b89a1fbc8cc42a27fde93a40516fbec0))
- **gates:** scope QA gate to required (block) for polecat run sessions ([#2224](https://github.com/nicsuzor/academicOps/issues/2224)) ([6416142](https://github.com/nicsuzor/academicOps/commit/6416142b8698ad1ab7bad042d1907dd8ff0cb8f2))

### Tests

- **gates:** regression test for audit-complete sentinel placement ([#2225](https://github.com/nicsuzor/academicOps/issues/2225)) ([388429b](https://github.com/nicsuzor/academicOps/commit/388429b09d2e552c8de2a0246348028ab2569688))
