"""
Interactive Dashboard for AI Training Sites Hiring Software Engineers

This module provides a web-based interactive dashboard for browsing and filtering
AI training sites that are actively hiring software engineers to train AI models.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum

# Try to import Streamlit for interactive dashboard
try:
    import streamlit as st
    from streamlit_option_menu import option_menu
    STREAMLIT_AVAILABLE = True
except ImportError:
    STREAMLIT_AVAILABLE = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TrainingType(Enum):
    """Type of AI training work"""
    MODEL_EVALUATION = "Model Evaluation"
    DATA_LABELING = "Data Labeling"
    PROMPT_ENGINEERING = "Prompt Engineering"
    CODE_REVIEW = "Code Review"
    TESTING = "Testing"
    ALL = "All"


class SiteStatus(Enum):
    """Current hiring status"""
    ACTIVELY_HIRING = "Actively Hiring"
    LIMITED_POSITIONS = "Limited Positions"
    WAITLIST = "Waitlist"
    SEASONAL = "Seasonal"


@dataclass
class AICrew:
    """Represents an AI training site/platform"""
    id: str
    name: str
    website: str
    description: str
    training_types: List[TrainingType]
    required_skills: List[str]
    pay_rate: Optional[Dict[str, float]]  # hourly/project rate
    hiring_status: SiteStatus
    locations: List[str]
    is_remote: bool
    application_url: str
    rating: float  # 1-5
    reviews_count: int
    max_earnings_monthly: Optional[float]
    min_experience_required: str  # entry, intermediate, advanced
    response_time_days: int
    tags: List[str]
    added_date: datetime
    last_updated: datetime


class AITrainingDashboard:
    """Main dashboard class for AI training sites"""
    
    def __init__(self):
        """Initialize the dashboard"""
        self.sites: List[AICrew] = []
        self.favorites: List[str] = []
        logger.info("AI Training Dashboard initialized")
    
    def add_site(self, site: AICrew) -> None:
        """Add an AI training site"""
        self.sites.append(site)
        logger.info(f"Added site: {site.name}")
    
    def add_sites_from_dict(self, sites_data: List[Dict]) -> None:
        """Add multiple sites from dictionary data"""
        for site_data in sites_data:
            try:
                site = AICrew(
                    id=site_data['id'],
                    name=site_data['name'],
                    website=site_data['website'],
                    description=site_data['description'],
                    training_types=[TrainingType(t) for t in site_data['training_types']],
                    required_skills=site_data.get('required_skills', []),
                    pay_rate=site_data.get('pay_rate'),
                    hiring_status=SiteStatus(site_data['hiring_status']),
                    locations=site_data.get('locations', []),
                    is_remote=site_data['is_remote'],
                    application_url=site_data['application_url'],
                    rating=site_data['rating'],
                    reviews_count=site_data.get('reviews_count', 0),
                    max_earnings_monthly=site_data.get('max_earnings_monthly'),
                    min_experience_required=site_data.get('min_experience_required', 'entry'),
                    response_time_days=site_data.get('response_time_days', 3),
                    tags=site_data.get('tags', []),
                    added_date=datetime.fromisoformat(site_data['added_date']),
                    last_updated=datetime.fromisoformat(site_data['last_updated'])
                )
                self.add_site(site)
            except (KeyError, ValueError) as e:
                logger.error(f"Error adding site: {e}")
    
    def search_sites(
        self,
        training_type: Optional[TrainingType] = None,
        min_rating: float = 0,
        remote_only: bool = False,
        actively_hiring_only: bool = False,
        required_skills: Optional[List[str]] = None,
        max_results: int = 50
    ) -> List[AICrew]:
        """
        Search for AI training sites with filters
        
        Args:
            training_type: Type of training work
            min_rating: Minimum rating (0-5)
            remote_only: Only remote positions
            actively_hiring_only: Only actively hiring sites
            required_skills: Must have at least one of these skills
            max_results: Maximum results to return
            
        Returns:
            List of matching sites
        """
        filtered = self.sites
        
        # Filter by training type
        if training_type and training_type != TrainingType.ALL:
            filtered = [
                s for s in filtered
                if training_type in s.training_types
            ]
        
        # Filter by rating
        filtered = [s for s in filtered if s.rating >= min_rating]
        
        # Filter by remote
        if remote_only:
            filtered = [s for s in filtered if s.is_remote]
        
        # Filter by hiring status
        if actively_hiring_only:
            filtered = [s for s in filtered if s.hiring_status == SiteStatus.ACTIVELY_HIRING]
        
        # Filter by required skills
        if required_skills:
            filtered = [
                s for s in filtered
                if any(skill in s.required_skills for skill in required_skills)
            ]
        
        # Sort by rating (highest first)
        filtered.sort(key=lambda x: x.rating, reverse=True)
        
        logger.info(f"Found {len(filtered)} matching sites")
        return filtered[:max_results]
    
    def get_top_rated_sites(self, limit: int = 10) -> List[AICrew]:
        """Get top rated sites"""
        sorted_sites = sorted(self.sites, key=lambda x: x.rating, reverse=True)
        return sorted_sites[:limit]
    
    def get_highest_paying_sites(self, limit: int = 10) -> List[AICrew]:
        """Get highest paying sites"""
        sites_with_pay = [
            s for s in self.sites
            if s.max_earnings_monthly is not None
        ]
        sorted_sites = sorted(
            sites_with_pay,
            key=lambda x: x.max_earnings_monthly,
            reverse=True
        )
        return sorted_sites[:limit]
    
    def get_sites_by_training_type(self, training_type: TrainingType) -> List[AICrew]:
        """Get all sites offering a specific training type"""
        return [s for s in self.sites if training_type in s.training_types]
    
    def add_to_favorites(self, site_id: str) -> None:
        """Add site to favorites"""
        if site_id not in self.favorites:
            self.favorites.append(site_id)
            logger.info(f"Added site {site_id} to favorites")
    
    def get_favorites(self) -> List[AICrew]:
        """Get favorite sites"""
        return [s for s in self.sites if s.id in self.favorites]
    
    def get_statistics(self) -> Dict:
        """Get dashboard statistics"""
        if not self.sites:
            return {}
        
        actively_hiring = len([s for s in self.sites if s.hiring_status == SiteStatus.ACTIVELY_HIRING])
        remote_sites = len([s for s in self.sites if s.is_remote])
        avg_rating = sum(s.rating for s in self.sites) / len(self.sites)
        
        stats = {
            'total_sites': len(self.sites),
            'actively_hiring': actively_hiring,
            'remote_sites': remote_sites,
            'average_rating': round(avg_rating, 2),
            'total_opportunities': len(self.sites),
        }
        
        # Training type distribution
        training_dist = {}
        for site in self.sites:
            for training_type in site.training_types:
                training_dist[training_type.value] = training_dist.get(training_type.value, 0) + 1
        stats['training_types'] = training_dist
        
        return stats
    
    def export_to_json(self, filename: str) -> None:
        """Export sites to JSON"""
        data = []
        for site in self.sites:
            site_dict = {
                'id': site.id,
                'name': site.name,
                'website': site.website,
                'description': site.description,
                'training_types': [t.value for t in site.training_types],
                'required_skills': site.required_skills,
                'pay_rate': site.pay_rate,
                'hiring_status': site.hiring_status.value,
                'locations': site.locations,
                'is_remote': site.is_remote,
                'application_url': site.application_url,
                'rating': site.rating,
                'reviews_count': site.reviews_count,
                'max_earnings_monthly': site.max_earnings_monthly,
                'min_experience_required': site.min_experience_required,
                'response_time_days': site.response_time_days,
                'tags': site.tags,
                'added_date': site.added_date.isoformat(),
                'last_updated': site.last_updated.isoformat()
            }
            data.append(site_dict)
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info(f"Exported {len(self.sites)} sites to {filename}")


def load_sample_data() -> List[Dict]:
    """Load sample AI training sites data"""
    return [
        {
            'id': '1',
            'name': 'Scale AI',
            'website': 'https://scale.com',
            'description': 'Leading data infrastructure platform for AI. Hiring software engineers to train and evaluate AI models.',
            'training_types': ['Model Evaluation', 'Data Labeling', 'Code Review'],
            'required_skills': ['Python', 'Machine Learning', 'API Integration'],
            'pay_rate': {'hourly': 25, 'project': 100},
            'hiring_status': 'Actively Hiring',
            'locations': ['San Francisco', 'Remote'],
            'is_remote': True,
            'application_url': 'https://scale.com/careers',
            'rating': 4.7,
            'reviews_count': 1240,
            'max_earnings_monthly': 8000,
            'min_experience_required': 'intermediate',
            'response_time_days': 2,
            'tags': ['High Pay', 'Fast Response', 'Flexible'],
            'added_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        },
        {
            'id': '2',
            'name': 'OpenAI Collaborative Training',
            'website': 'https://openai.com',
            'description': 'OpenAI is hiring software engineers for collaborative AI training projects.',
            'training_types': ['Prompt Engineering', 'Model Evaluation', 'Testing'],
            'required_skills': ['Python', 'NLP', 'System Design'],
            'pay_rate': {'hourly': 30, 'project': 150},
            'hiring_status': 'Actively Hiring',
            'locations': ['San Francisco', 'Remote'],
            'is_remote': True,
            'application_url': 'https://openai.com/careers',
            'rating': 4.8,
            'reviews_count': 890,
            'max_earnings_monthly': 10000,
            'min_experience_required': 'advanced',
            'response_time_days': 3,
            'tags': ['Premium Pay', 'Industry Leader', 'AI Innovation'],
            'added_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        },
        {
            'id': '3',
            'name': 'Anthropic Training Program',
            'website': 'https://anthropic.com',
            'description': 'Anthropic is actively recruiting software engineers for AI safety research and training.',
            'training_types': ['Model Evaluation', 'Code Review', 'Testing'],
            'required_skills': ['Python', 'Machine Learning', 'Data Analysis'],
            'pay_rate': {'hourly': 28, 'project': 120},
            'hiring_status': 'Actively Hiring',
            'locations': ['San Francisco', 'Remote'],
            'is_remote': True,
            'application_url': 'https://anthropic.com/careers',
            'rating': 4.6,
            'reviews_count': 450,
            'max_earnings_monthly': 9000,
            'min_experience_required': 'intermediate',
            'response_time_days': 2,
            'tags': ['Safety Focus', 'Research', 'Competitive'],
            'added_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        },
        {
            'id': '4',
            'name': 'Appen',
            'website': 'https://appen.com',
            'description': 'Global platform for AI training and data collection. Multiple positions for software engineers.',
            'training_types': ['Data Labeling', 'Model Evaluation', 'Prompt Engineering'],
            'required_skills': ['Python', 'Data Processing', 'Quality Assurance'],
            'pay_rate': {'hourly': 15, 'project': 50},
            'hiring_status': 'Actively Hiring',
            'locations': ['Global', 'Remote'],
            'is_remote': True,
            'application_url': 'https://appen.com/careers',
            'rating': 3.8,
            'reviews_count': 2100,
            'max_earnings_monthly': 4500,
            'min_experience_required': 'entry',
            'response_time_days': 5,
            'tags': ['Entry Level', 'Global', 'Flexible Hours'],
            'added_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        },
        {
            'id': '5',
            'name': 'Outlier AI',
            'website': 'https://outlier.ai',
            'description': 'Recruiting software engineers for AI model training and prompt engineering tasks.',
            'training_types': ['Prompt Engineering', 'Code Review', 'Model Evaluation'],
            'required_skills': ['Python', 'Writing', 'Problem Solving'],
            'pay_rate': {'hourly': 20, 'project': 80},
            'hiring_status': 'Actively Hiring',
            'locations': ['Remote'],
            'is_remote': True,
            'application_url': 'https://outlier.ai/careers',
            'rating': 4.3,
            'reviews_count': 680,
            'max_earnings_monthly': 6500,
            'min_experience_required': 'entry',
            'response_time_days': 3,
            'tags': ['Writing Focus', 'Quick Onboarding', 'Flexible'],
            'added_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        },
        {
            'id': '6',
            'name': 'Labelbox',
            'website': 'https://labelbox.com',
            'description': 'AI training data platform hiring software engineers for data annotation and evaluation.',
            'training_types': ['Data Labeling', 'Model Evaluation', 'Testing'],
            'required_skills': ['Python', 'APIs', 'Data Management'],
            'pay_rate': {'hourly': 22, 'project': 90},
            'hiring_status': 'Limited Positions',
            'locations': ['San Francisco', 'Remote'],
            'is_remote': True,
            'application_url': 'https://labelbox.com/careers',
            'rating': 4.4,
            'reviews_count': 340,
            'max_earnings_monthly': 7000,
            'min_experience_required': 'intermediate',
            'response_time_days': 4,
            'tags': ['Enterprise', 'Data Focus', 'Professional'],
            'added_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        },
        {
            'id': '7',
            'name': 'Hugging Face',
            'website': 'https://huggingface.co',
            'description': 'Open-source AI community platform hiring for model training and evaluation.',
            'training_types': ['Model Evaluation', 'Code Review', 'Testing'],
            'required_skills': ['Python', 'Deep Learning', 'Open Source'],
            'pay_rate': {'hourly': 26, 'project': 110},
            'hiring_status': 'Actively Hiring',
            'locations': ['Remote'],
            'is_remote': True,
            'application_url': 'https://huggingface.co/careers',
            'rating': 4.5,
            'reviews_count': 520,
            'max_earnings_monthly': 8500,
            'min_experience_required': 'intermediate',
            'response_time_days': 2,
            'tags': ['Open Source', 'Community', 'Flexible'],
            'added_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        },
        {
            'id': '8',
            'name': 'Lambda Labs',
            'website': 'https://lambdalabs.com',
            'description': 'AI infrastructure provider recruiting software engineers for training pipeline development.',
            'training_types': ['Testing', 'Code Review', 'Model Evaluation'],
            'required_skills': ['Python', 'Infrastructure', 'System Design'],
            'pay_rate': {'hourly': 24, 'project': 105},
            'hiring_status': 'Limited Positions',
            'locations': ['Remote'],
            'is_remote': True,
            'application_url': 'https://lambdalabs.com/careers',
            'rating': 4.2,
            'reviews_count': 280,
            'max_earnings_monthly': 7500,
            'min_experience_required': 'advanced',
            'response_time_days': 3,
            'tags': ['Infrastructure', 'Technical', 'Specialized'],
            'added_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        },
        {
            'id': '9',
            'name': 'DataAnnotation',
            'website': 'https://www.dataannotation.tech',
            'description': 'AI training platform for engineers to contribute to model improvement.',
            'training_types': ['Prompt Engineering', 'Model Evaluation', 'Data Labeling'],
            'required_skills': ['Problem Solving', 'Communication', 'Attention to Detail'],
            'pay_rate': {'hourly': 18, 'project': 60},
            'hiring_status': 'Actively Hiring',
            'locations': ['Remote'],
            'is_remote': True,
            'application_url': 'https://www.dataannotation.tech/careers',
            'rating': 4.1,
            'reviews_count': 420,
            'max_earnings_monthly': 5500,
            'min_experience_required': 'entry',
            'response_time_days': 4,
            'tags': ['Quick Start', 'Flexible Hours', 'Growing'],
            'added_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        },
        {
            'id': '10',
            'name': 'Cohere Training',
            'website': 'https://cohere.com',
            'description': 'NLP model creator hiring software engineers for advanced AI training tasks.',
            'training_types': ['Prompt Engineering', 'Model Evaluation', 'Code Review'],
            'required_skills': ['Python', 'NLP', 'Machine Learning'],
            'pay_rate': {'hourly': 27, 'project': 130},
            'hiring_status': 'Actively Hiring',
            'locations': ['Toronto', 'Remote'],
            'is_remote': True,
            'application_url': 'https://cohere.com/careers',
            'rating': 4.6,
            'reviews_count': 310,
            'max_earnings_monthly': 8800,
            'min_experience_required': 'intermediate',
            'response_time_days': 2,
            'tags': ['NLP Specialist', 'Competitive', 'Research'],
            'added_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        }
    ]


def display_streamlit_dashboard(dashboard: AITrainingDashboard) -> None:
    """Display interactive Streamlit dashboard"""
    st.set_page_config(
        page_title="AI Training Dashboard",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🤖 AI Training Sites - Hiring Software Engineers")
    st.markdown("Find opportunities to train AI models and earn money")
    
    # Sidebar filters
    with st.sidebar:
        st.header("🔍 Filters")
        
        # Training type filter
        training_type_options = [t.value for t in TrainingType]
        selected_training = st.selectbox(
            "Training Type",
            training_type_options
        )
        training_type = TrainingType(selected_training) if selected_training != "All" else TrainingType.ALL
        
        # Rating filter
        min_rating = st.slider(
            "Minimum Rating",
            min_value=0.0,
            max_value=5.0,
            value=3.5,
            step=0.1
        )
        
        # Remote filter
        remote_only = st.checkbox("Remote Only", value=True)
        
        # Hiring status filter
        actively_hiring_only = st.checkbox("Actively Hiring Only", value=True)
        
        # Skills filter
        all_skills = set()
        for site in dashboard.sites:
            all_skills.update(site.required_skills)
        
        selected_skills = st.multiselect(
            "Required Skills (any)",
            sorted(list(all_skills))
        )
    
    # Main content area with tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🔎 Search Results",
        "⭐ Top Rated",
        "💰 Highest Paying",
        "❤️ Favorites",
        "📊 Statistics"
    ])
    
    # Tab 1: Search Results
    with tab1:
        filtered_sites = dashboard.search_sites(
            training_type=training_type,
            min_rating=min_rating,
            remote_only=remote_only,
            actively_hiring_only=actively_hiring_only,
            required_skills=selected_skills if selected_skills else None
        )
        
        st.subheader(f"Found {len(filtered_sites)} opportunities")
        
        for site in filtered_sites:
            with st.container():
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.subheader(site.name)
                    st.write(site.description)
                    
                    # Tags
                    tag_cols = st.columns(len(site.tags))
                    for i, tag in enumerate(site.tags):
                        with tag_cols[i]:
                            st.write(f"🏷️ {tag}")
                
                with col2:
                    st.metric("Rating", f"{site.rating}⭐", delta=f"{site.reviews_count} reviews")
                    st.write(f"Status: {site.hiring_status.value}")
                
                with col3:
                    if site.pay_rate:
                        hourly = site.pay_rate.get('hourly', 'N/A')
                        st.metric("Hourly Rate", f"${hourly}")
                    if site.max_earnings_monthly:
                        st.metric("Max Monthly", f"${int(site.max_earnings_monthly)}")
                
                # Skills and details
                st.write(f"**Skills Required:** {', '.join(site.required_skills)}")
                st.write(f"**Training Types:** {', '.join(t.value for t in site.training_types)}")
                st.write(f"**Experience Level:** {site.min_experience_required}")
                st.write(f"**Typical Response Time:** {site.response_time_days} days")
                
                col_apply, col_favorite = st.columns(2)
                with col_apply:
                    if st.button(f"Apply Now", key=f"apply_{site.id}"):
                        st.success(f"Opening {site.application_url}")
                
                with col_favorite:
                    if st.button(f"❤️ Add to Favorites", key=f"fav_{site.id}"):
                        dashboard.add_to_favorites(site.id)
                        st.success("Added to favorites!")
                
                st.divider()
    
    # Tab 2: Top Rated
    with tab2:
        top_sites = dashboard.get_top_rated_sites(limit=10)
        st.subheader("⭐ Top Rated AI Training Sites")
        
        for idx, site in enumerate(top_sites, 1):
            st.write(f"{idx}. **{site.name}** - {site.rating}⭐ ({site.reviews_count} reviews)")
            st.write(f"   {site.description}")
            if site.max_earnings_monthly:
                st.write(f"   💰 Max earnings: ${int(site.max_earnings_monthly)}/month")
            st.divider()
    
    # Tab 3: Highest Paying
    with tab3:
        highest_paying = dashboard.get_highest_paying_sites(limit=10)
        st.subheader("💰 Highest Paying Opportunities")
        
        for idx, site in enumerate(highest_paying, 1):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"{idx}. **{site.name}**")
                st.write(f"   {site.description}")
            with col2:
                st.metric("Max Monthly", f"${int(site.max_earnings_monthly)}")
            st.divider()
    
    # Tab 4: Favorites
    with tab4:
        favorites = dashboard.get_favorites()
        if favorites:
            st.subheader(f"❤️ Your Favorites ({len(favorites)})")
            for site in favorites:
                st.write(f"**{site.name}** - {site.rating}⭐")
                st.write(site.description)
                st.divider()
        else:
            st.info("No favorites yet! Add some sites from the search results.")
    
    # Tab 5: Statistics
    with tab5:
        st.subheader("📊 Dashboard Statistics")
        stats = dashboard.get_statistics()
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Sites", stats.get('total_sites', 0))
        with col2:
            st.metric("Actively Hiring", stats.get('actively_hiring', 0))
        with col3:
            st.metric("Remote Opportunities", stats.get('remote_sites', 0))
        with col4:
            st.metric("Avg Rating", f"{stats.get('average_rating', 0):.1f}⭐")
        
        st.divider()
        
        # Training type distribution
        st.subheader("Training Types Available")
        training_dist = stats.get('training_types', {})
        if training_dist:
            st.bar_chart(training_dist)


def display_cli_dashboard(dashboard: AITrainingDashboard) -> None:
    """Display CLI-based dashboard"""
    import os
    
    while True:
        os.system('clear' if os.name == 'posix' else 'cls')
        
        print("\n" + "="*80)
        print("🤖 AI TRAINING SITES - HIRING SOFTWARE ENGINEERS 🤖")
        print("="*80)
        print("\nMain Menu:")
        print("1. Search for opportunities")
        print("2. View top rated sites")
        print("3. View highest paying sites")
        print("4. View all training types")
        print("5. View statistics")
        print("6. Export data")
        print("7. Exit")
        
        choice = input("\nSelect an option (1-7): ").strip()
        
        if choice == '1':
            print("\n" + "-"*80)
            print("SEARCH OPTIONS")
            print("-"*80)
            
            print("\nTraining Types:")
            for i, t in enumerate(TrainingType, 1):
                if t != TrainingType.ALL:
                    print(f"{i}. {t.value}")
            
            training_choice = input("\nSelect training type (1-5 or press Enter for all): ").strip()
            training_type = None
            if training_choice.isdigit() and 1 <= int(training_choice) <= 5:
                training_type = list(TrainingType)[int(training_choice) - 1]
            
            min_rating = float(input("Minimum rating (0-5, default 3.5): ") or "3.5")
            remote_only = input("Remote only? (y/n, default y): ").lower() != 'n'
            actively_hiring = input("Actively hiring only? (y/n, default y): ").lower() != 'n'
            
            results = dashboard.search_sites(
                training_type=training_type,
                min_rating=min_rating,
                remote_only=remote_only,
                actively_hiring_only=actively_hiring
            )
            
            print("\n" + "-"*80)
            print(f"SEARCH RESULTS ({len(results)} opportunities)")
            print("-"*80)
            
            for site in results:
                print(f"\n📍 {site.name}")
                print(f"   Rating: {site.rating}⭐ ({site.reviews_count} reviews)")
                print(f"   {site.description}")
                if site.pay_rate:
                    hourly = site.pay_rate.get('hourly', 'N/A')
                    print(f"   Hourly Rate: ${hourly}")
                if site.max_earnings_monthly:
                    print(f"   Max Monthly: ${int(site.max_earnings_monthly)}")
                print(f"   Apply: {site.application_url}")
            
            input("\nPress Enter to continue...")
        
        elif choice == '2':
            print("\n" + "-"*80)
            print("TOP RATED SITES")
            print("-"*80)
            
            top_sites = dashboard.get_top_rated_sites()
            for idx, site in enumerate(top_sites, 1):
                print(f"\n{idx}. {site.name} - {site.rating}⭐")
                print(f"   Reviews: {site.reviews_count}")
                if site.max_earnings_monthly:
                    print(f"   Max Monthly: ${int(site.max_earnings_monthly)}")
            
            input("\nPress Enter to continue...")
        
        elif choice == '3':
            print("\n" + "-"*80)
            print("HIGHEST PAYING SITES")
            print("-"*80)
            
            highest = dashboard.get_highest_paying_sites()
            for idx, site in enumerate(highest, 1):
                print(f"\n{idx}. {site.name}")
                print(f"   Max Monthly Earnings: ${int(site.max_earnings_monthly)}")
                print(f"   Rating: {site.rating}⭐")
            
            input("\nPress Enter to continue...")
        
        elif choice == '4':
            print("\n" + "-"*80)
            print("TRAINING TYPES AVAILABLE")
            print("-"*80)
            
            for training_type in TrainingType:
                if training_type != TrainingType.ALL:
                    sites = dashboard.get_sites_by_training_type(training_type)
                    print(f"\n{training_type.value}: {len(sites)} opportunities")
                    for site in sites[:3]:
                        print(f"   - {site.name}")
            
            input("\nPress Enter to continue...")
        
        elif choice == '5':
            print("\n" + "-"*80)
            print("DASHBOARD STATISTICS")
            print("-"*80)
            
            stats = dashboard.get_statistics()
            for key, value in stats.items():
                if isinstance(value, dict):
                    print(f"\n{key}:")
                    for k, v in value.items():
                        print(f"   {k}: {v}")
                else:
                    print(f"\n{key}: {value}")
            
            input("\nPress Enter to continue...")
        
        elif choice == '6':
            filename = input("Enter filename (default: ai_training_sites.json): ").strip() or "ai_training_sites.json"
            dashboard.export_to_json(filename)
            print(f"\n✅ Data exported to {filename}")
            input("\nPress Enter to continue...")
        
        elif choice == '7':
            print("\n👋 Goodbye!")
            break
        
        else:
            print("\n❌ Invalid option. Please try again.")
            input("\nPress Enter to continue...")


def main():
    """Main entry point"""
    # Initialize dashboard
    dashboard = AITrainingDashboard()
    
    # Load sample data
    sample_data = load_sample_data()
    dashboard.add_sites_from_dict(sample_data)
    
    logger.info(f"Loaded {len(dashboard.sites)} AI training sites")
    
    # Display dashboard
    if STREAMLIT_AVAILABLE:
        display_streamlit_dashboard(dashboard)
    else:
        print("\n⚠️  Streamlit not installed. Using CLI interface...")
        print("To use the interactive web dashboard, install Streamlit:")
        print("   pip install streamlit streamlit-option-menu")
        display_cli_dashboard(dashboard)


if __name__ == "__main__":
    main()
