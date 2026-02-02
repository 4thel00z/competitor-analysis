# Cost Estimation Guidelines

## Complexity Levels

### Simple (2-8 hours)

Straightforward features with well-known patterns.

| Indicator | Examples |
|-----------|----------|
| Standard CRUD | User profile, settings page |
| Basic UI | Buttons, forms, lists, modals |
| Simple endpoints | GET/POST with minimal logic |
| Config toggles | Feature flags, preferences |
| Static content | Landing pages, help docs |

### Medium (8-24 hours)

Moderate complexity or integration work.

| Indicator | Examples |
|-----------|----------|
| Multi-step flows | Checkout, onboarding wizard |
| 3rd-party APIs | Stripe, Twilio, OAuth |
| Custom components | Date pickers, rich editors |
| Data aggregation | Dashboards, basic reports |
| RBAC | Role-based permissions |

### Complex (24-80 hours)

Significant architecture or specialized knowledge.

| Indicator | Examples |
|-----------|----------|
| Complex algorithms | Search ranking, recommendations |
| Multi-system orchestration | Distributed workflows |
| Real-time collab | Live editing, presence |
| Custom engines | Report builders, rule engines |
| ML/AI integration | Classification, NLP features |
| Security-critical | SSO/SAML, audit systems |

## Hour Ranges by Complexity

| Complexity | Min | Max | Typical |
|------------|-----|-----|---------|
| simple | 2 | 8 | 4 |
| medium | 8 | 24 | 16 |
| complex | 24 | 80 | 40 |

## Adjustment Factors

Apply when applicable:

| Factor | Adjustment |
|--------|------------|
| Unfamiliar tech stack | +25-50% |
| High security requirements | +20-30% |
| Complex UI/animations | +15-25% |
| Extensive test coverage | +20-30% |
| Documentation required | +10-15% |

## Categories

| Category | Description |
|----------|-------------|
| core | Primary product value |
| integration | External service connections |
| ui-ux | Visual/interaction features |
| security | Auth, permissions, compliance |
| analytics | Data, reports, insights |
| collaboration | Multi-user features |
| automation | Triggers, workflows, schedules |
| admin | Settings, management, config |
