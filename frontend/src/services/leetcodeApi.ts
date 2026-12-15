/**
 * LeetCode API Service
 * Fetches real LeetCode profile data
 */

export interface LeetCodeStats {
  username: string
  totalSolved: number
  totalSubmissions: number
  easySolved: number
  mediumSolved: number
  hardSolved: number
  acceptanceRate: number
  languagesUsed: string[]
  ranking: number
  realData: boolean
}

/**
 * Fetch real LeetCode profile data
 * Uses unofficial LeetCode GraphQL API
 */
export const fetchLeetCodeProfile = async (username: string): Promise<LeetCodeStats> => {
  try {
    // LeetCode GraphQL endpoint
    const query = `
      query userProfilePublicProfile($username: String!) {
        userProfilePublicProfile(username: $username) {
          haveFollowed
          siteRanking
          userName
          userAvatar
          realName
          aboutMe
          userSlug
          isCurrentUserFollowing
          isFollowing
          totalQuestions
          totalFriends
          totalFavoritesQuestions
          totalUpvotes
          totalDownvotes
          totalComments
          totalSubmitTimes
          totalAcceptedSubmitTimes
          medalCount
          rank
          badges {
            id
            displayName
            icon
            medal {
              slug
              config {
                badgeName
              }
            }
          }
          socialAccounts {
            network
            url
          }
          categoryDiscussCount
          userDiscussCount
          categoryProblemsSolvedBeats {
            categorySlug
            difficulty
            percentile
          }
          skillTags {
            tagName
            problemsSolved
          }
          problemsSolvedBeats
        }
      }
    `;

    const variables = { username };

    const response = await fetch('https://leetcode.com/graphql', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
      },
      body: JSON.stringify({ query, variables })
    });

    if (!response.ok) {
      throw new Error(`HTTP Error: ${response.status}`);
    }

    const data = await response.json();

    if (data.errors) {
      throw new Error(data.errors[0]?.message || 'GraphQL Error');
    }

    const profile = data.data?.userProfilePublicProfile;

    if (!profile) {
      throw new Error('User not found');
    }

    // Extract submission data
    const statsResponse = await fetchLeetCodeStats(username);

    return {
      username,
      totalSolved: profile.totalQuestions || 0,
      totalSubmissions: profile.totalSubmitTimes || 0,
      easySolved: statsResponse.easySolved || 0,
      mediumSolved: statsResponse.mediumSolved || 0,
      hardSolved: statsResponse.hardSolved || 0,
      acceptanceRate: statsResponse.acceptanceRate || 0,
      languagesUsed: extractLanguages(profile.skillTags) || [],
      ranking: profile.siteRanking || 999999,
      realData: true
    };
  } catch (error) {
    console.error('Error fetching LeetCode profile:', error);
    throw error;
  }
};

/**
 * Fetch detailed submission statistics
 */
const fetchLeetCodeStats = async (username: string) => {
  try {
    const query = `
      query userSubmitStatsGlobal($username: String!) {
        userSubmitStatsGlobal(username: $username) {
          acSubmissionNum {
            difficulty
            count
            submissions
          }
        }
      }
    `;

    const response = await fetch('https://leetcode.com/graphql', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
      },
      body: JSON.stringify({ query, variables: { username } })
    });

    const data = await response.json();

    if (data.errors) {
      console.warn('Error fetching submission stats:', data.errors[0]?.message);
      return { easySolved: 0, mediumSolved: 0, hardSolved: 0, acceptanceRate: 0 };
    }

    const submissions = data.data?.userSubmitStatsGlobal?.acSubmissionNum || [];

    let easySolved = 0;
    let mediumSolved = 0;
    let hardSolved = 0;
    let totalAccepted = 0;
    let totalSubmissions = 0;

    submissions.forEach((item: any) => {
      if (item.difficulty === 'Easy') {
        easySolved = item.count;
        totalAccepted += item.count;
        totalSubmissions += item.submissions;
      } else if (item.difficulty === 'Medium') {
        mediumSolved = item.count;
        totalAccepted += item.count;
        totalSubmissions += item.submissions;
      } else if (item.difficulty === 'Hard') {
        hardSolved = item.count;
        totalAccepted += item.count;
        totalSubmissions += item.submissions;
      }
    });

    const acceptanceRate = totalSubmissions > 0 
      ? parseFloat(((totalAccepted / totalSubmissions) * 100).toFixed(2))
      : 0;

    return {
      easySolved,
      mediumSolved,
      hardSolved,
      acceptanceRate
    };
  } catch (error) {
    console.error('Error fetching submission stats:', error);
    return { easySolved: 0, mediumSolved: 0, hardSolved: 0, acceptanceRate: 0 };
  }
};

/**
 * Extract programming languages from skill tags
 */
const extractLanguages = (skillTags: any[]): string[] => {
  if (!skillTags || !Array.isArray(skillTags)) return [];

  const languages = [
    'Python', 'Java', 'C++', 'C#', 'JavaScript', 'TypeScript',
    'Go', 'Rust', 'SQL', 'PHP', 'Kotlin', 'Ruby'
  ];

  const used: string[] = [];

  skillTags.forEach((skill: any) => {
    const tagName = skill.tagName || '';
    if (languages.some(lang => tagName.includes(lang))) {
      const lang = languages.find(l => tagName.includes(l));
      if (lang && !used.includes(lang)) {
        used.push(lang);
      }
    }
  });

  return used.length > 0 ? used : ['Unknown'];
};

/**
 * Validate LeetCode username
 */
export const validateLeetCodeUsername = (username: string): boolean => {
  const regex = /^[a-zA-Z0-9_-]{1,20}$/;
  return regex.test(username);
};

/**
 * Generate roadmap based on problem count
 */
export const generateRoadmapFromStats = (stats: LeetCodeStats) => {
  const totalSolved = stats.totalSolved;

  if (totalSolved < 10) {
    return {
      level: 'Beginner',
      duration: '8 weeks',
      phases: [
        { phase: 1, title: 'Foundation: Arrays & Strings', weeks: 2, problems: 30 },
        { phase: 2, title: 'Trees & Graphs', weeks: 2, problems: 25 },
        { phase: 3, title: 'Dynamic Programming', weeks: 2, problems: 20 },
        { phase: 4, title: 'Interview Patterns', weeks: 1, problems: 15 }
      ]
    };
  } else if (totalSolved < 50) {
    return {
      level: 'Intermediate',
      duration: '7 weeks',
      phases: [
        { phase: 1, title: 'Strengthen Weak Areas', weeks: 1, problems: 20 },
        { phase: 2, title: 'Medium Level Mastery', weeks: 3, problems: 40 },
        { phase: 3, title: 'Hard Problem Patterns', weeks: 2, problems: 15 },
        { phase: 4, title: 'Mock Interviews', weeks: 1, problems: 10 }
      ]
    };
  } else {
    return {
      level: 'Advanced',
      duration: '5 weeks',
      phases: [
        { phase: 1, title: 'Hard Deep Dive', weeks: 2, problems: 25 },
        { phase: 2, title: 'System Design', weeks: 2, problems: 12 },
        { phase: 3, title: 'Final Polish', weeks: 1, problems: 8 }
      ]
    };
  }
};

/**
 * Analyze topic gaps from stats
 */
export const analyzeTopicGaps = (stats: LeetCodeStats) => {
  const totalSolved = stats.totalSolved;
  const easyRatio = stats.easySolved / (totalSolved || 1);
  const mediumRatio = stats.mediumSolved / (totalSolved || 1);
  const hardRatio = stats.hardSolved / (totalSolved || 1);

  const gaps = [
    {
      topic: 'Arrays',
      currentLevel: Math.min(5, Math.floor(easyRatio * 5) + 1),
      targetLevel: 5,
      problemCount: Math.max(5, 10 - Math.floor(easyRatio * 10)),
      priority: easyRatio < 0.4 ? ('high' as const) : ('medium' as const)
    },
    {
      topic: 'Trees',
      currentLevel: Math.min(5, Math.floor(mediumRatio * 5) + 1),
      targetLevel: 5,
      problemCount: Math.max(5, 15 - Math.floor(mediumRatio * 15)),
      priority: mediumRatio < 0.3 ? ('high' as const) : ('medium' as const)
    },
    {
      topic: 'Dynamic Programming',
      currentLevel: Math.min(5, Math.floor(hardRatio * 5) + 1),
      targetLevel: 4,
      problemCount: Math.max(10, 25 - Math.floor(hardRatio * 25)),
      priority: 'high' as const
    },
    {
      topic: 'Graphs',
      currentLevel: Math.min(5, Math.floor(mediumRatio * 4)),
      targetLevel: 4,
      problemCount: 15,
      priority: 'medium' as const
    },
    {
      topic: 'Strings',
      currentLevel: Math.min(5, Math.floor(easyRatio * 5)),
      targetLevel: 4,
      problemCount: 10,
      priority: 'medium' as const
    },
    {
      topic: 'Backtracking',
      currentLevel: Math.min(5, Math.floor(hardRatio * 4)),
      targetLevel: 3,
      problemCount: 12,
      priority: hardRatio < 0.1 ? ('high' as const) : ('medium' as const)
    }
  ];

  return gaps;
};
