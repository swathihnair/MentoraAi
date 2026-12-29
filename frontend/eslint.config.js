import parser from '@typescript-eslint/parser'
import plugin from '@typescript-eslint/eslint-plugin'

const flatRecommended = plugin.configs?.flat?.recommended?.rules
  ?? plugin.configs?.recommended?.rules
  ?? {}

// Legacy plugin configs key rules without the plugin prefix; normalize them.
const recommendedRules = Object.fromEntries(
  Object.entries(flatRecommended).map(([name, severity]) => [
    name.startsWith('@typescript-eslint/') ? name : `@typescript-eslint/${name}`,
    severity,
  ]),
)

export default [
  { ignores: ['dist', 'coverage', 'node_modules', '*.log'] },
  {
    files: ['**/*.{ts,tsx}'],
    languageOptions: {
      parser,
      parserOptions: {
        ecmaFeatures: { jsx: true },
        sourceType: 'module',
      },
    },
    plugins: { '@typescript-eslint': plugin },
    rules: {
      ...recommendedRules,
      // The codebase uses `any` for untyped API payloads; tighten later.
      '@typescript-eslint/no-explicit-any': 'off',
      '@typescript-eslint/no-unused-vars': [
        'error',
        {
          argsIgnorePattern: '^_',
          varsIgnorePattern: '^_',
          caughtErrorsIgnorePattern: '^_',
        },
      ],
    },
  },
]
