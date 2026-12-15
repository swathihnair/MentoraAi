import { useState } from 'react'
import { ExternalLink, ChevronDown, ChevronUp, CheckCircle, Circle } from 'lucide-react'

interface Problem {
  id: number
  title: string
  difficulty: 'Easy' | 'Medium' | 'Hard'
  slug: string
  url: string
  topics: string[]
  acceptance_rate: number
  solved?: boolean
}

interface RoadmapProblemsListProps {
  phase_number: number
  title: string
  topics: string[]
  target_problems: number
  difficulty_range: string
}

// Sample LeetCode problems by topic (in production, fetch from backend)
const PROBLEMS_BY_TOPIC: Record<string, Problem[]> = {
  'Arrays': [
    { id: 1, title: 'Two Sum', difficulty: 'Easy', slug: 'two-sum', url: 'https://leetcode.com/problems/two-sum', topics: ['Arrays', 'Hash Table'], acceptance_rate: 48.3, solved: false },
    { id: 15, title: '3Sum', difficulty: 'Medium', slug: '3sum', url: 'https://leetcode.com/problems/3sum', topics: ['Arrays', 'Two Pointers'], acceptance_rate: 32.1, solved: false },
    { id: 11, title: 'Container With Most Water', difficulty: 'Medium', slug: 'container-with-most-water', url: 'https://leetcode.com/problems/container-with-most-water', topics: ['Arrays', 'Two Pointers'], acceptance_rate: 52.3, solved: false },
    { id: 42, title: 'Trapping Rain Water', difficulty: 'Hard', slug: 'trapping-rain-water', url: 'https://leetcode.com/problems/trapping-rain-water', topics: ['Arrays', 'Dynamic Programming'], acceptance_rate: 54.0, solved: false },
  ],
  'Strings': [
    { id: 3, title: 'Longest Substring Without Repeating Characters', difficulty: 'Medium', slug: 'longest-substring-without-repeating-characters', url: 'https://leetcode.com/problems/longest-substring-without-repeating-characters', topics: ['Strings', 'Sliding Window'], acceptance_rate: 33.9, solved: false },
    { id: 5, title: 'Longest Palindromic Substring', difficulty: 'Medium', slug: 'longest-palindromic-substring', url: 'https://leetcode.com/problems/longest-palindromic-substring', topics: ['Strings', 'Dynamic Programming'], acceptance_rate: 32.3, solved: false },
    { id: 20, title: 'Valid Parentheses', difficulty: 'Easy', slug: 'valid-parentheses', url: 'https://leetcode.com/problems/valid-parentheses', topics: ['Strings', 'Stack'], acceptance_rate: 40.5, solved: false },
  ],
  'Hash Maps': [
    { id: 1, title: 'Two Sum', difficulty: 'Easy', slug: 'two-sum', url: 'https://leetcode.com/problems/two-sum', topics: ['Hash Table'], acceptance_rate: 48.3, solved: false },
    { id: 49, title: 'Group Anagrams', difficulty: 'Medium', slug: 'group-anagrams', url: 'https://leetcode.com/problems/group-anagrams', topics: ['Hash Table', 'Strings'], acceptance_rate: 61.9, solved: false },
    { id: 36, title: 'Valid Sudoku', difficulty: 'Medium', slug: 'valid-sudoku', url: 'https://leetcode.com/problems/valid-sudoku', topics: ['Hash Table', 'Matrix'], acceptance_rate: 54.5, solved: false },
  ],
  'Linked Lists': [
    { id: 2, title: 'Add Two Numbers', difficulty: 'Medium', slug: 'add-two-numbers', url: 'https://leetcode.com/problems/add-two-numbers', topics: ['Linked List', 'Math'], acceptance_rate: 33.5, solved: false },
    { id: 19, title: 'Remove Nth Node From End of List', difficulty: 'Medium', slug: 'remove-nth-node-from-end-of-list', url: 'https://leetcode.com/problems/remove-nth-node-from-end-of-list', topics: ['Linked List', 'Two Pointers'], acceptance_rate: 36.6, solved: false },
    { id: 206, title: 'Reverse Linked List', difficulty: 'Easy', slug: 'reverse-linked-list', url: 'https://leetcode.com/problems/reverse-linked-list', topics: ['Linked List'], acceptance_rate: 70.6, solved: false },
  ],
  'Sorting': [
    { id: 56, title: 'Merge Intervals', difficulty: 'Medium', slug: 'merge-intervals', url: 'https://leetcode.com/problems/merge-intervals', topics: ['Sorting', 'Array'], acceptance_rate: 51.4, solved: false },
    { id: 179, title: 'Largest Number', difficulty: 'Medium', slug: 'largest-number', url: 'https://leetcode.com/problems/largest-number', topics: ['Sorting', 'String'], acceptance_rate: 36.4, solved: false },
  ],
  'Binary Trees': [
    { id: 94, title: 'Binary Tree Inorder Traversal', difficulty: 'Easy', slug: 'binary-tree-inorder-traversal', url: 'https://leetcode.com/problems/binary-tree-inorder-traversal', topics: ['Binary Tree', 'Stack'], acceptance_rate: 65.9, solved: false },
    { id: 101, title: 'Symmetric Tree', difficulty: 'Easy', slug: 'symmetric-tree', url: 'https://leetcode.com/problems/symmetric-tree', topics: ['Binary Tree', 'DFS'], acceptance_rate: 56.3, solved: false },
    { id: 105, title: 'Construct Binary Tree from Preorder and Inorder Traversal', difficulty: 'Medium', slug: 'construct-binary-tree-from-preorder-and-inorder-traversal', url: 'https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal', topics: ['Binary Tree'], acceptance_rate: 60.4, solved: false },
  ],
  'Graphs': [
    { id: 200, title: 'Number of Islands', difficulty: 'Medium', slug: 'number-of-islands', url: 'https://leetcode.com/problems/number-of-islands', topics: ['Graphs', 'DFS', 'BFS'], acceptance_rate: 60.1, solved: false },
    { id: 207, title: 'Course Schedule', difficulty: 'Medium', slug: 'course-schedule', url: 'https://leetcode.com/problems/course-schedule', topics: ['Graphs', 'Topological Sort'], acceptance_rate: 50.9, solved: false },
  ],
  'Dynamic Programming': [
    { id: 70, title: 'Climbing Stairs', difficulty: 'Easy', slug: 'climbing-stairs', url: 'https://leetcode.com/problems/climbing-stairs', topics: ['Dynamic Programming'], acceptance_rate: 54.0, solved: false },
    { id: 62, title: 'Unique Paths', difficulty: 'Medium', slug: 'unique-paths', url: 'https://leetcode.com/problems/unique-paths', topics: ['Dynamic Programming', 'Matrix'], acceptance_rate: 65.9, solved: false },
    { id: 10, title: 'Regular Expression Matching', difficulty: 'Hard', slug: 'regular-expression-matching', url: 'https://leetcode.com/problems/regular-expression-matching', topics: ['Dynamic Programming', 'Strings'], acceptance_rate: 29.3, solved: false },
  ],
}

export default function RoadmapProblemsList({ phase_number, title, topics, target_problems, difficulty_range }: RoadmapProblemsListProps) {
  const [expanded, setExpanded] = useState(false)
  const [solvedCount, setSolvedCount] = useState(0)

  // Get problems for this phase based on topics
  const getProblemsForPhase = () => {
    const problems: Problem[] = []
    topics.forEach(topic => {
      if (PROBLEMS_BY_TOPIC[topic]) {
        problems.push(...PROBLEMS_BY_TOPIC[topic])
      }
    })
    // Remove duplicates and limit to target_problems
    const unique = Array.from(new Map(problems.map(p => [p.id, p])).values())
    return unique.slice(0, target_problems)
  }

  const problems = getProblemsForPhase()

  const getDifficultyColor = (difficulty: string) => {
    switch(difficulty) {
      case 'Easy': return 'bg-green-100 text-green-800 border-green-300'
      case 'Medium': return 'bg-yellow-100 text-yellow-800 border-yellow-300'
      case 'Hard': return 'bg-red-100 text-red-800 border-red-300'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const handleProblemSolved = (problemId: number) => {
    // This would update in backend
    setSolvedCount(prev => prev + 1)
  }

  return (
    <div className="comic-panel border-3 border-teal bg-white">
      {/* Header - Always Visible */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full p-4 flex items-center justify-between hover:bg-teal/5 transition-colors"
      >
        <div className="flex items-center gap-3 flex-1 text-left">
          <div className="w-8 h-8 rounded-full bg-teal text-white flex items-center justify-center font-bold text-sm">
            {phase_number}
          </div>
          <div className="flex-1">
            <h4 className="font-comic font-bold text-lg uppercase">{title}</h4>
            <p className="text-xs text-ink-light">{problems.length} problems • {difficulty_range}</p>
          </div>
          <div className="text-right mr-2">
            <p className="font-bold text-sm text-teal">{solvedCount}/{target_problems}</p>
            <p className="text-xs text-ink-light">Solved</p>
          </div>
        </div>
        {expanded ? <ChevronUp size={24} /> : <ChevronDown size={24} />}
      </button>

      {/* Expanded Content */}
      {expanded && (
        <div className="p-4 border-t-2 border-teal/20 space-y-3">
          {/* Topics */}
          <div className="mb-4">
            <p className="text-xs font-bold text-ink-light mb-2 uppercase">Topics to Master:</p>
            <div className="flex flex-wrap gap-2">
              {topics.map(topic => (
                <span key={topic} className="px-3 py-1 bg-teal/10 text-teal font-bold text-xs rounded border border-teal/30">
                  {topic}
                </span>
              ))}
            </div>
          </div>

          {/* Problems List */}
          <div className="space-y-2">
            <p className="text-xs font-bold text-ink-light uppercase">Problems to Solve:</p>
            {problems.length > 0 ? (
              problems.map(problem => (
                <div key={problem.id} className={`p-3 rounded border-2 flex items-start gap-3 cursor-pointer hover:shadow-md transition-all ${
                  problem.solved ? 'bg-green-50 border-green-300' : 'bg-gray-50 border-gray-200'
                }`}>
                  <button
                    onClick={() => handleProblemSolved(problem.id)}
                    className="mt-1 flex-shrink-0"
                  >
                    {problem.solved ? (
                      <CheckCircle size={20} className="text-green-600" />
                    ) : (
                      <Circle size={20} className="text-gray-400 hover:text-gray-600" />
                    )}
                  </button>

                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex-1">
                        <a
                          href={problem.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="font-comic font-bold text-sm text-cobalt hover:underline flex items-center gap-1 group"
                        >
                          {problem.title}
                          <ExternalLink size={14} className="opacity-0 group-hover:opacity-100 transition-opacity" />
                        </a>
                        <p className="text-xs text-ink-light mt-1">ID: {problem.id} • {problem.acceptance_rate}% acceptance</p>
                      </div>
                      <span className={`px-2 py-1 rounded text-xs font-bold whitespace-nowrap border ${getDifficultyColor(problem.difficulty)}`}>
                        {problem.difficulty}
                      </span>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-xs text-ink-light italic">Problems loading...</p>
            )}
          </div>

          {/* Progress Bar */}
          <div className="mt-4 pt-4 border-t border-teal/20">
            <div className="flex justify-between mb-2">
              <span className="text-xs font-bold">Phase Progress</span>
              <span className="text-xs font-bold text-teal">{Math.round((solvedCount / target_problems) * 100)}%</span>
            </div>
            <div className="w-full bg-gray-300 h-3 rounded-full overflow-hidden">
              <div
                className="bg-teal h-3 rounded-full transition-all"
                style={{ width: `${(solvedCount / target_problems) * 100}%` }}
              />
            </div>
          </div>

          {/* Action Button */}
          <div className="pt-2">
            <button className="w-full btn-comic-sm bg-teal text-paper hover:bg-teal/80">
              View More Problems →
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
